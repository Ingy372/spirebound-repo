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
- "no on the mounts. tibias mounts look like tough powerful animals or whimsical silly rides. we are getting closer i suppose, but its still not there. the sitting view on the ram also looks a little funny. i think what it really comes down to is the level of detail. the shading, detail work, line work, looks thoughtful and detailed. your work is almost there, the deer is probably the closest. but it still could have another pass or two and the color work blended a bit better, the line work cleaned up just a bit. the ox is the furthest off. his horns are drawn facing the camera instead of like the tibia bull and having the horns coming out of the head the right way." (2026-12-20, round 2 of the mounts built on a base) → The gap is finish, not idea. Every new part is finished to the standard of the base's own untouched pixels beside it: the same number of tone steps per material, the same dithering between them, highlights and darkest accents placed the same way, an outline that is black on the shadow side and a dark tone of the local colour on the lit side; no seam where new meets old, no doubled or stair-stepped line. A mount has a character on purpose: a tough, powerful animal or a whimsical silly ride, never a plain one. Horns grow from the head the way they do on the Tibia look facing the same way (east: the near horn from the side of the poll sweeping forward, the far one mostly hidden), never a U facing the camera. A rider is checked on the mount stage, not by eye.
- "love it all execpt the chest. why does it have a spikey chest?" (2026-12-20, the Chime Hart, round 3) → This level of finish is the standard for the mounts built on a base. Fur is never drawn as a saw-tooth edge: a ruff, bib or mane meets the hide in one gentle curve with at most two or three small soft tufts, blended by a mid tone, and the silhouette there is one clean curve with the outline unbroken. A ragged fringe left over from the base is redrawn, never kept.
- "Yes, approved" (2026-12-20, the Chime Hart's east standing frame, round 4, after the chest was redrawn as a smooth bib) → This frame is the standard of finish for every mount built on a base (`art/STYLE_BOOK.md`, entry `chime_hart_east`). It is frozen: no pixel of it changes, the throat patch included, without Jay's word. Every later mount frame is looked at beside it at 6x and at 1x before the lead sees it.
- "the steer and the icons look good, approved" (2026-12-21, the Hornwater Steer's east standing frame, round 7) → Frozen like the hart: no pixel changes without Jay's word (`art/STYLE_BOOK.md`, entry `hornwater_steer_east`). What got it through after "the horns are drawn wrong": horns seen from the side and growing out of the head, a face lighter than the coat with a dark eye and its own pale muzzle, a collar that goes round the neck, a humped back line, and a coat drawn as light and shadow masses with locks on top.
- "is the rider sitting to low on the ram vs the horse?" (2026-12-21, the Horned Grazer, round 4) → He was: his shoulders cleared the horse's back by 5 px and the ram's by 1. The client draws the rider at a fixed place, so the fix is always in the mount. A mount's back line at the seat is matched to its Tibia base's by measurement (the mount's top edge under the rider's coat, in pixels above the ground, beside the base ridden the same way), so the rider sits on it and not in it; the height comes out of the top of the body, never the legs.
- "Yes, approved" (2026-12-21, the Horned Grazer's east standing frame and the rider's seat, round 5) → Frozen like the hart and the steer (`art/STYLE_BOOK.md`, entry `horned_grazer_east`). All three east standing frames are approved.
- "Yes, playtest only" (2026-12-21, `QUESTIONS.md` Q165, asked whether the mounts built on Tibia's frames may go into the game on his PC for playtesting with the shop and the shared copy left out) → A finished mount built on a base may be installed in the client on Jay's PC for playtests. Its sprites and work files stay under `.local/` and are never committed, and it is not sold or offered in the shop, until Jay says otherwise.
- "a big issue is its stuck trying to draw the deer looking at the camera, rather than the direction it should be facing" (2026-12-21, the Chime Hart's south and north views, round 2) → For every view of every mount: the head points where the animal is going in that view. It never turns to show the camera its profile or its face. Facing south the nose leads toward the bottom of the screen and we look down on the top of the head and the antlers or horns; facing north the nose leads away to the top and we see the back of the skull, the ears and the antlers, no face. The test: if the eye and the side of the muzzle show as they do in the east or west drawing, the head is still looking at the camera.
- "the north drawing of the deer is literally headless? the drawing of the west face is distorted. the chest is waaaay in front of the legs. south drawing is close, the eyes are off, antlers need a bit of work and the blue collar needs to look a little more fitted to the neck." (2026-12-21, the Chime Hart's four directions, round 6) → Checks for every direction of every mount before it goes to the lead: (1) there is a head, unmistakable at 1x, in every view; seen from behind it is still a full-size head on a visible neck with both ears and the muzzle beyond, never a bump. (2) The face is the same animal as the approved frame: muzzle length, eye place, brow, jaw and ear compared feature by feature. (3) The legs stand under the chest: how far the chest front stands ahead of the front leg is measured on the approved frame and matched. (4) Two eyes seen from above sit level, the same size and the same distance from the nose line. (5) A collar or strap lies on the neck as a fitted band: curved with the neck, the same width all round, shaded where it turns away. (6) Antlers and horns read as the approved frame's turned: clear main beams, clean tines, no tangle where they cross.
- "x.x no. the south drawings eyes dont match any other facing. the norths chest is to big and puffy again, the west drawing is stretched and doesnt look anything like the drawing above it. in terms of leg placement or body style." (2026-12-21, the Chime Hart's four directions, round 8) → Jay judges each view against the Tibia frame directly above it. For every direction of a mount built on a base: the body outline, the back and belly lines, all four leg positions and the pose are the base's own frame for that direction, pixel-close, with no stretching; only the head, antlers or horns, coat, markings and tack are ours, and the head goes where the base's head is. Never move a view's legs or chest to copy another view. Before a view goes to the lead, lay ours over the base (body only) and report the count of outline pixels that differ. The eye is the same eye in every facing: same size, dark tone, light catch, brow and face colours as the approved frame, drawn for that angle.
- "ok, unless we are creating some TOTALLY unique like a ufo or something that does not pre-exist in tibia, tibias art rules are what we follow. the east drawing is the only one acceptable. south should only have one eye, the blue collar is still off, the antlers are sideways. north is still crazy bumpy, west is much better, the chest is copying the chest of the deer above, but our deer doesnt have so much fluff at the chest. so it needs to be cleaned up." (2026-12-21, the Chime Hart's four directions, round 10) → Anything with a Tibia counterpart is drawn the way Tibia draws that view. Before drawing a view, read the base's frame for it feature by feature: how many eyes show, where the head points, where each antler or horn sits and which way its tines go, where the tack lies, how smooth the outline is; ours does the same. For a base whose south frame is its east frame turned about the diagonal and whose north is its west turned (check it: the Chime Hart's base is, pixel for pixel), ours is built the same way from our approved east and west. Never carry over a feature of the base that our animal lacks (a fluffy chest fringe on a short-coated deer): the outline there becomes our animal's own clean line, inside the base's. Outlines of head, neck and shoulder are smooth continuous curves: no steps, notches or lumps.
- "for the stag we are 95% there. the chest on north and west are still off as well as the blue collar. south is good and east is good." (2026-12-21, the Chime Hart's four directions, round 11) → South and east are settled and frozen. A marking or piece of tack must read as the same thing in every view: the chest is the approved view's chest seen from the other side (same depth, the bib the same tall band on the breast front, never a patch under the belly), and a collar is a band right round the neck at the same place and width with the bell at the throat, never a strap across the shoulder. After turning a side view for north or south, look at that view by itself at 1x and 6x and touch up tack and markings there by hand if the turn leaves them reading wrong, keeping the outline.
- "no. the chest does for north and west do not match the chest of east and south for the deer." (2026-12-21, the Chime Hart's four directions, round 13) → A part Jay has approved in one view is never redrawn to resemble it in another view: the approved pixels themselves (shape, tone steps, outline, the tack's width and where it sits) are taken, mirrored or turned, and fitted onto the other view's base frame, changing only what that frame's different pose forces. Two rounds of a west chest drawn "like" east's were both sent back.

## What he liked (keep doing)

- "yes!! that is it. we finally got the tibia face down." Faces built the way Tibia builds them (style book).
- "mane looks good. eyes look good." / "This is much much closer." / "the horse looks nice": hand-drawn finish over a correct underlay, by a Fable session.
- Marked-up close-ups from Jay (a circled notch) fix a thing in one round: when a note is vague, send him a large gridded picture to circle.

- **2026-12-22, the Chime Hart's west and north, v14 (the lead passed it and should not have):** "for the 10th time. the chest on the west and north images are still wrong. if you measure pixels from neck to chest on the south and east facing, it is waaaay smaller than the chest to neck on west and north." Rule: before a second view goes anywhere, measure it against the approved view in pixels (collar to chest bottom, back line to chest bottom, chest front to saddle) and put the numbers in the report; v14's chest hung 8 rows lower under the back line than east's. When a Tibia base frame for one direction is in a different pose from the approved view (685's west has its head down and a deep fringe), do not fit our animal to it: use the approved view mirrored on the base's seat.
- **2026-12-22, the Chime Hart's west and north, v15 (east mirrored):** "that is getting closer. i can see you have just copied and flipped the images i approved of. it should have a different drawing and facing for those directions. make it match closer to the orginal tibia drawing. BUT DONT TOUCH THE CHEST." Rule: a second view is never the approved view flipped. Its body, legs, saddle and tail follow the Tibia base frame for that direction; the part Jay approved (here head, neck, collar, bib, chest) is carried over pixel for pixel and the two are joined (`kit/hartw16.py`).
- **2026-12-22, the Chime Hart's west, v16:** "examine the legs and chest and youi will see a clear ledge in the deers chest. what is the issue here, why is this taking so much work ... what can we do to improve this pipeline because its clearly not working." What was wrong with the pipeline, agreed with Jay the same day ("Yes, go ahead"): (1) parts were pasted between frames by script and the joins showed; (2) Tibia look 685's east and west standing frames are different poses, so the chest approved on east never belonged on the west body; (3) notes were fixed literally in one region and the whole figure was not looked at again. Rules: check a base's four standing frames share one pose before starting a mount on it (`construct.py poses`); no multi-view sprite goes to the lead or Jay until the seam and proportion checker passes (`construct.py seams`); where a chest meets a leg, the leg sits under the breast and the outline runs from one into the other with no shelf; offer Jay the marking page when a note names a spot.
- **2026-12-22, the Chime Hart's west, v17 (two spots circled):** "we are much closer on the the deer. the saddle abruptly stops and can be blended better, also there is a cut off foot at the bottom that needs to be finished." Rules: tack keeps its border all the way round, also where the neck or a join crosses it; every leg that starts is finished down to a hoof on the ground line the other hooves stand on, never a stub.

## 2026-12-22, Arcanist second addon (the sash, sketch B), four standing views

- [ ] "sash needs more detail. its close, but it looks a little weird rather than cool." Rule: an addon is a style upgrade a player chases. A plain band with dots is not enough: give it things worth looking at (layered cloth, a buckle or brooch, tassels, a richer book) and make it sit on the body like worn clothing, not a stripe laid over it.

## 2026-12-22, Arcanist second addon (the Ember Gauntlets, sketch A), standing south and east

- [ ] "the fire on the side view is at a forward slant. it should be up and down in the hand. other than that i love it" Rule: a flame, torch or anything that burns stands straight up and down on the screen from the hand that holds it, in every view. If it has to clear the body, move the hand, never lean the flame. (Its tip may curl a pixel as it flickers; its body does not slant.)
- What worked ("i love it"): the tall flame with a small white-hot core as the big change to the figure's shape; blackened steel plates with ember-red seams and only a thin gilt rim, so the mantle keeps the gold.
- **Approved, 2026-12-22, the four standing views (south, east, north, west, both looks):** "gauntlets are good, install them". What it took: the flame upright from the fist in the side view, a full torch flame beside the head from behind, and the far hand's flame standing in front of the brow facing west.

## 2026-12-23, Floor 2 creature sketches (HL9): the Hornguard sent back

- [ ] "For the hornguard I don't like any. The design is cool but it's all broken for the facing west. For color and concept I like C." (The sheet showed south and east; he wrote west.) Rule: a soldier's side view must read as a person first: head, body and legs clear, the lean of our standing figures. A shield is never laid flat toward the viewer in the side view, where it swallows the figure: it goes on the far arm behind the body line, on the back, or stood on the ground. A sketch of anything that carries a shield or a banner shows south, east AND west, so the broken side is found before he sees it.
- What he picked the same day, for the record: "on the image with bone or spined bull I would say A. On the sheep with horns I would say A. On the small lizard I would go with A. On the bigger lizard/dragon I would say B. ... Hornguard slinger A."

## 2026-12-23, Floor 1 wardens and the Ember Sprite (PL4), standing east frames sent back

- [ ] "certain aspects are drawn almost still facing the camera instead of facing east like it is suppose to. the are concepts are good ideas, but it looks funny" (the Vault Warden, Keep Warden, Drowned Warden, Deep Sentinel and Ember Sprite; the concepts stand). Rule: in a frame that faces east, every part faces east. Anything carried is seen from its side or its edge: a round shield is a narrow ellipse on the far or near arm, never a full disc turned to the viewer; a key, an anchor, a lantern or a weapon shows its side. The visor, the face and any crest or cross on a helm sit on the east side of the head, not in the middle of it. The chest is three-quarter, as Tibia's knight looks facing east. Before an east frame goes to the lead, go over it part by part and ask of each "which way does this face?"; one part turned to the camera sends the whole figure back. Redraw the figure's facing whole, never patch the one part.
- The same day he approved the four Floor 2 standing frames (Crowned Aurochs, Fell Wether, Mesa Wyrmling, Sunscale): "approve hl9-four-standing-frames".

## 2026-12-23, the first ten NPCs on the NPC kit (PL5), sent back

- [ ] "they were drawn with a visable mouth or open mouth. tibias native art doesnt do that" Rule: no face has a mouth. Tibia's small faces are eyes and shading only: a woman's or an older face is told by cheek and brow tones and the line of the jaw, never by a lip pixel. The head library holds no mouth, and nothing downstream adds one.
- [ ] "everyone with an apron, it looks like a box they are holding" Rule: clothing lies on the body. An apron follows the chest and belly it covers (its edges turn with the body, its strings go round the neck and waist, it shades as the body under it does) and never stands out from the figure as a flat, light rectangle.
- [ ] "all npc's calves are drawn huge for some reason. they also look like they are bent at the knee." Rule: legs are straight and slim when a figure stands: the calf is no wider than the thigh above it, the knee is not a step or a bulge in the outline, and the leg runs in one line from hip to boot. Compare the legs with a Tibia citizen's standing frame before a figure goes to the lead.

## 2026-12-23, the Floor 1 wardens redrawn facing east, and the four-view animals: Jay's answers

- Approved: the Vault Warden facing east; the Ember Sprite facing east ("fire lantern looks good"); the Crowned Aurochs and the Sunscale in four views. Frozen: no pixel changes without Jay's word.
- [ ] "the knight at the top needs to have his mace pointing east. also his helmet got pointy at the face and his color scheme is a little distorted." (the Keep Warden facing east) Rules: a weapon in the hand points the way the figure faces, never back behind him. Turning a figure does not change its design: the helm keeps the shape of the frame he was shown first (a rounded great helm stays rounded, no beak), and its colours stay exactly as they were (no extra shading laid over the plate or cloth to show the turn).
- [ ] "the one with the anchors arm is to long." (the Drowned Warden facing east) Rule: an arm is an arm's length. When something carried stands too far away, bring the thing closer; never stretch the arm to reach it. Measure the reaching arm against the hanging one before a figure goes to the lead.
- [ ] "the fell pony was never approved. i dont like the neck/head area still." (shown under the seated robed riders) Rule: nothing is built on a piece Jay has not approved: riders are not shown on a mount whose own frame is still open. The pony's head and neck are redrawn as their own piece, east standing frame only, beside Tibia horse 435's head and neck.

## 2026-12-23, the Keep Warden's second east frame and the pony head sketches: Jay's answers

- Approved: the Drowned Warden and the Ember Sprite facing east. Frozen.
- [ ] "the shield looks much better. make the mace straight up and down." (the Keep Warden facing east, his mace held out pointing east) Rule: a weapon at rest is carried upright in the hand, head up and shaft vertical, clear of what the other arm holds; it is not levelled at the way he faces. Change only the thing he named: the gate he praised stays as it is.
- [ ] "i dont like any of the sketchs. i took a picture of the area on the horse we have. this is the area that is messed up and needs work. everything else on the pony is good." (three redrawn heads and necks for the Fell Pony; his crop is the underside of the jaw, the throat and the front of the neck down to the breast strap) Rules: when Jay names a fault, find the exact pixels before drawing anything, and ask for a crop when his words do not place it; redrawing more than the faulty place throws away work he likes. On the pony only that region is reworked: the line from jaw to throat to chest is one clean curve, with no notch cut up behind the jaw and no kink in the neck's front.

## 2026-12-23, the spell effects seen as in-game GIFs: Jay's answers

- Everything he did not name stands (the other effects, the long arrow, the war banner's look).
- [ ] "for spells, undying oath needs more work. i dont have words for it, it just looks wrong? very foreign to tibia." Rule (the lead's reading, for every effect): no vector magic circles, thin rings, runes or glows from another game. Before an effect is drawn, Tibia's own effects of the nearest kind (holy, energy, ice, earth, water) are opened in fxview beside it and their language is matched: chunky pixel clusters, few frames, a strong silhouette; still ours.
- "the war banner is ok depending on what its used for. it should be some kinda of team area buff that from the flag everyone x amount of tiles away receives it as long as they are in the area. or maybe it plants for 2-3 seconds and fades so players know it was active and as long as your around the player you get the effect." (the look stands; the behaviour is the spell session's)
- [ ] "santified ground is another strange one. i dont like it."
- [ ] "volt strike is another strange one, the fire is ok, the blue throws it off and makes it hard to tell whats happening." Rule: one hit, one reading. Two colours fighting on one tile hide what happened; keep the part that reads and drop or rethink the other.
- [ ] "icefalls initial circles i dont like. it should have a different indicator, same for fire circles." Rule: a warning on the ground is a clear tile-sized mark in the game's own manner, never a circle drawn as a sigil.
- [ ] "the rocks falling for skybrand looks little out of place."
- [ ] "water ring also looks out of place."
- He also said, on approving the redraws for installing: "i dont have any desired look. i just want it to look like additional effects that players have never seen for custom spells" and "i would want to see everything in game before giving final approval." Rule: no spell look is final until Jay has seen it play in the game (the effect filmer, art/workbench/fxcap.py).

## 2026-12-23, the seven redrawn spell effects seen in game: Jay's answer

- "volt strike has a weird pause on it. as long as that doesnt happen when actually casting the spell its fine. skybrand the rocks on the old one you originally made were better, i just had issue with the circles. the warning on the new one is better, if you can bring the rock fall back from the old one. everything else on spells is approved."
- Rule: when Jay sends a spell back, find out which piece of it he means before redrawing everything it shows. Skybrand's fault was the warning circles, not the rocks; the rocks were redrawn for nothing and went back to the first drawing.
- Rule: a film of two spells cast one after the other reads as one spell with a pause. Film each spell alone, and say on the page when a clip holds more than one cast.

## 2026-12-23, the Keep Warden's upright mace and the Fell Pony's throat: Jay's answers

- Approved: the Keep Warden facing east with the mace held upright; the Fell Pony's reworked throat (jaw to throat to chest as one curve). Frozen. The throat is on all 36 pony frames.

## 2026-12-24, the thirteen Floor 1 cousins' sketch sheets: Jay's answers

- [ ] "needs another pass. there is a lot broken and more that could be detailed." (sheet 3, the four people)
- [ ] "everything just looks a bit sloppy. there could be more detail added to just about everything." (sheet 2, the Dusk bosses)
- [ ] "this one is probably the worst." (sheet 1: Pen Rat, Vault Rat, Frenzied Boar, the Undermother, Duskfang)
- Rules (the lead's reading): Jay judges a sketch as he would the sprite, so "rough" does not exist for him. No sheets of recolours with parts blocked on top. One direction per creature (the lead picks), drawn as a finished standing east and south frame at game size: clean dark outline, tone steps, no stray pixels, no part floating or cut off, the new feature built into the body and not pasted over it, detail at the level of our approved originals or better. A small creature must still read as what it is at game size (the rats as rats). The artist looks at the picture at game size and 4x, as Jay will, before the lead sees it.

## 2026-12-24, the thirteen Floor 1 cousins as finished frames: Jay's answers

- [ ] "everything approved except wolf. it needs a total rework. the legs, body, head, all of it are off." (sheet 1: the Pen Rat, Vault Rat, Frenzied Boar and the Undermother are approved; Duskfang is redrawn from nothing, not over the moonhowl)
- "the orginal artwork is almost stronger than the new" (sheet 2, the Dusk bosses: approved)
- "the originals look better than the new stuff you produced ... ill accept all of the art work for the original side. not a fan of the new work" (sheet 3, the four people: Lanternless Kett, Vigil-Captain Ossery, the Page-Thief and Deadeye Sorrel keep the looks they wear today; no more work on them)
- Rules (the lead's reading): a cousin made by re-toning an approved look and adding parts to it is weaker than the look it started from; when the base does not carry the idea, draw the creature from nothing. A wolf starts from the camera tool's block and Tibia's wolf: four legs standing under the body, a wolf's head with ears, muzzle and a readable eye in every view.

## 2026-12-24, Floor 2's seven fish (item icons): Jay's answer

- [ ] "fish arent bad but you could do another pass. i know your work is better. it could use a little more detail"
- Rules (the lead's reading): a fish icon carries scale rows, fin rays, a lit back and a shaded belly, an eye with a highlight, and its own marking drawn strongly enough to name it at game size. Whiskers and fins never hang under the body where they read as legs (the Stone Loach's barbels). The same goes for any small creature drawn as an item.

## 2026-12-24, Duskfang drawn from nothing: Jay's answer

- [ ] "the worlds head is not detailed enough. the south image is honestly reminding me of a fish. it needs another pass. the legs look good." (the legs are kept as drawn)
- Rules (the lead's reading): a head Jay judges needs a brow, an eye with a lid and a highlight, a cheek ruff, a muzzle with nose and jaw line, and ears with an inner shadow. A south view made by turning the east can read as a tapering fish (fins along one edge, a tail at the top): look at the turned view by itself at game size, and when it does not read, draw the south as its own drawing: shoulders wider than the hips, a neck, both ears up, the legs outside the body.

## 2026-12-24, three of the approved cousins sent back for new key frames: Jay's answers

- [ ] "i dont like this rat at all. i think we would better drawing a 'giant rat' and making those the vault rats. scale it a little bigger, not to terribly much. tight up the detail on it." (the Vault Rat)
- [ ] "this pose is honestly more of an idle pose it could strike, but this is not a good pose for a monster" (the Pen Rat sitting up with its cheese)
- [ ] "i cant identify what hes holding or what the bouncing silver balls are about. try again please. also the view is to zoomed in, could i see this again game sized?" (the Grey Foreman's maul and chain of stones)
- Rules (the lead's reading): a monster stands in a pose it can fight from, never an idle one. A creature carries one plain thing that reads at game size; small hanging extras read as noise. Every sheet shows game size large and first, with the enlargement beside it.

## 2026-12-24, the eight cousins' four-view sheets (north, west and walks): Jay's answers

- Approved: the Undermother, Gloamthorn, the Frenzied Boar and the Dimming Prism.
- [ ] "the reeds on its back are to still, they need to move with it" (Old Siltjaw's walk)
- [ ] "this pose is honestly more of an idle pose it could strike, but this is not a good pose for a monster upon further inspection." (the Pen Rat; a new standing frame on all fours is drawn, see the section above)
- Rule (the lead's reading): anything that grows from or hangs on a creature (reeds, pods, cloth, a tail) moves with its walk; a part that stands still while the body moves reads as pasted on.

## 2026-12-24, the three new key frames and Duskfang's second pass: Jay's answers

- Approved: the Vault Rat as a giant rat.
- "no teeth showing, it looks strange. i honestly prefer our old mouse look over the new one" (the Pen Rat: closed, it keeps the look it wears today)
- [ ] "the pick crosses his body when he looks east and not when he looks south. since he has a shield, lets lean towards not having it cross his body facing east and keep the south drawing" (the Grey Foreman: only the east is redrawn; the south is kept)
- [ ] "were even further off base. examine it to tibias war wolf. the south drawing is really rough, the legs on east drawing are off, and head is way off." (Duskfang, after the head and the separate south drawing)
- Rules (the lead's reading): a thing a creature carries sits the same way in every view. When a creature has a close Tibia counterpart, lay that look's frame beside ours at the same scale and match its construction mass by mass (head against body, skull, ear, muzzle, neck, shoulder, back line, where each leg leaves the body and lands, tail) before any detail; ours differs only in coat and its own features. One view at a time: nothing else is drawn until the east is approved. The south of a four-legged creature is the east turned about the diagonal, as Tibia does it; drawing it separately was a mistake.

## 2026-12-24, the new spell looks and weapon strike roughs shown as still strips: Jay's answers

- [ ] On the three spell look items: "i need to see gifs of all spells happening in game. cant judge well from a still image. but what i can see, it doesnt look right. it looks like its from another game"
- [ ] On the weapon strike roughs: "all of this looks like its from a totall different game. im also not sure what im looking at for half of this? are these spell animations?"
- Rule (the lead's reading): a spell look, missile or weapon strike never goes to Jay as a still strip. It is filmed in the game (a character casting or shooting at a monster) beside today's look for the same spell, with one plain line saying what it is.
- Rule (the lead's reading): missiles and hits are drawn to Tibia's measured manner (`art/effects/hand/TIBIA_MANNER.md`): Tibia's size on the tile, a one-pixel line in the colour's own darkest tone, five or six tones from a lit point, 6 to 8 frames that grow, let go and break up.

## 2026-12-25, every spell filmed in the game: Jay's answers (SP3)

- [ ] Vanguard: "i am not satisfied with what im seeing down to lvl 49 for the vanguard. all of his spells are either a puff, a shield rising and popping, a gray slash or a red and gray slash. it doesnt have to be insane graphics, but mix it up so every strike isnt the same as the last one."
- [ ] Ranger: "same issue with ranger. a majority of its spells are a gray splatter showing something hit, but so far like 6-7 spells are share the same grey splat. all of the light spells and spells with green effects looks cool."
- [ ] Arcanist: "eye of the tempest is weird. it starts with fire indicators and then lighting hits. heart of cinders fire animation looks off. like its from another game. sundering bolt has no spell animation. for casters this shouldnt happen. searing brand is broken, spell is going off. skybrands rocks falling looks like something from a different game to a degree. it can use work. it looks better on meteor rain, but i would still like the rocks worked on."
- [ ] All classes: "the last spell any class unlocks should be the coolest looking visually. i think worldfire should be replaced with elemental chaos, and have fire, ice, and lighting going off in one spell."
- Mystic: "i dont see a list of the mystics spells" (to be filmed).
- Rules (the session's reading): two different strikes of one class never share a look; ranks of one spell may. A warning is in the element of what lands. A caster's spell always shows something on the caster and on the target. Before blaming a drawing, check that the game shows it: the grey splat was the engine's hit mark lying over ours.

## 2026-12-25, the Hornguard's first picture and the three wardens' four views: Jay's answer

- [ ] "maybe. it needs editing. for some reason, the hornguard, the drowned warden, vault warden, and keep warden all have a heavy lean back on the east and west frames. there is also two more issues. the camera angle (unless it was taken at that angle on purpose) and the fact the the south drawing has the weapons behind the monster instead of in front. doesnt seem to be the case with the keep warden."
- Rule (the lead's reading, measured): one camera for all four views. A standing figure's top goes to the upper left facing north, east, south and west alike, as Tibia's do; west is never the east drawing mirrored and leaned the other way, and north and south are not drawn upright beside slanted sides. The slant alone reads as falling backward: the pose must carry the head and shoulders over the front foot, knees bent, feet apart, and the east view turns a little toward us so the breast shows. Tool: `art/sketches/onecam.py`.
- Rule: what he holds before him is in front of the body facing south, and behind it facing north.

## 2026-12-25, the class walks, the Grey Foreman's pick and Duskfang: Jay's answers

- Approved: the Ember Sprite, Sunscale, the Mesa Wyrmling, the Fell Wether, the Crowned Aurochs' walk, the giant Vault Rat, the gentler arm swing, and the new walk on the Arcanist man and the Mystic man.
- [ ] The Vanguard: "the walk is approved for all but vanguard. the sword is point the wrong direction for the east walk. correct me if im wrong please, but shouldnt it be in front of him to match the other views?" Rule: a weapon carried ahead is ahead in every view. Check the side views on their own: one pose in space can still come out pointing down the leg through the side camera.
- [ ] The Grey Foreman: "not quite. try again, the pick should be held straight up and down, like the spear in the original picture it was modeled after."
- [ ] Duskfang, east: "no, the feet are to round, the body is a weird shape, the head is getting better but it still is off. the tail looks like another leg". Rule (the lead's reading): legs have joints and flat paws; a back has a shoulder, a dip and a rump; a tail leaves the rump and hangs clear behind in the coat's colour. Redraw from the look-alike's build, part by part; never patch a drawing he has sent back twice.

## 2026-12-25 (evening), the Grey Foreman's pick, the wardens' camera, Duskfang: Jay's answers

- [x] Duskfang, east, built on the war wolf: "approve pl4-duskfang-east-on-war-wolf". Standing a figure on a fitting Tibia figure's own frames (read locally, never committed) is the way that won.
- [ ] The Grey Foreman (the pick at the spear's angle, on our granite warden): "am i seeing a pickaxe and a spear in this image...? it looks like a dark pole is being held or floating. also i cant tell which direction he is facing. if his head and eyes are looking west, then it matches where the pick should be. if hes looking east, then the pick is behind him." Rule: when a figure is built over another, nothing of the old weapon may be left; the face must plainly look the way he walks; the weapon is on the side he faces. He is not built on the granite warden's east frame again (that frame's face points west; the granite warden in the game has the same fault, noted, not yet redrawn).
- [ ] The Vault Warden standing tall, built from shapes: "im not sure what happened to all the wardens. but the camera angle looks super funky on them all." Rule: no more figures built from shaded shapes under our own camera; the wardens and the Hornguard stand on a big Tibia humanoid's frames, one first (the Vault Warden), the rest after his answer.

## 2026-12-25, the Mystic's spells filmed in the game, and who draws: Jay's answers

- "a session of fable needs to do all artwork. spells included" Rule: spell looks are drawn by a Fable session. The 55 looks an Opus session drew for SP3 are not approved and are never installed; they are ideas at most.
- [ ] "bloomburst is starting to overuse the vines for the spells animation. this spell sounds like flowers should appear and then burst. can we work with that?"
- [ ] "rejuvenate shared the same flower spell animation as a few others now."
- [ ] "thornfield looks almost the same as a few others ive seen now."
- [ ] "lifeward and lifeseed share the same animation."
- [ ] "icefall is almost a copy of another spell ive seen im pretty sure."
- [ ] "verdant renewal is naother reused animation im pretty sure. same for overgrowth.."
- [ ] "wildheart same flower animation"
- [ ] "winters breath should look much better visually as one of the last unlocks. same for world root."
- What the spell table shows (he was right each time): the one flower is on 13 Mystic spells, the thorns on 15, the ice crystals on 6, the leaf bubble on 4. Icefall, Glacier Core, Winter's Breath and Hoarfrost Prison are the same ice; Verdant Renewal, Verdant Surge, Wildheart, Worldroot and Sanctuary Bloom are thorns then the flower; Overgrowth, Thornfield, Bramble Maw and Worldvine Grasp are the same thorns.
- Rules (the session's reading): no two spells of a class share an animation. A spell's name says what it shows (Bloomburst: flowers open, then burst). Vines and the one flower are used up: a new look needs a shape the class does not have yet. The last unlocks are the showpieces. A batch of four goes to Jay first; the rest wait for his answer.
- 2026-12-25, on the first Fable spell films: "some of the gif's are very low quality. i cant see enough detail to give correction". The films were cut to half their pixels and 255 colours; use `art/workbench/clearfilm.py`.
- 2026-12-25, on Bloomburst and Worldroot: "bloomburst: its still to simple for what i was imagining. give a quick area of green flowers followed by red flowers only around the caster. the red flowers are what burst and do damage. worldroot doesnt match the game. we have a lot of big flashy spells. when a group is together, might end up being a lot to keep track of. lets keep buffs visable much smaller scale. i know what i said about the last spell thing, but this is a buff. so it doesnt have to be that grand". Rule: buffs are small, on the person only (art/CLAUDE.md).

## 2026-12-25 (late), the Vault Warden approved; Duskfang's walk, the Vanguard's swing, the Grey Foreman: Jay's answers

- [x] The Vault Warden stood on a big Tibia warrior: "approve pl4-vault-warden-on-tibia-warrior". The way is settled for every guard: stand him on a fitting big Tibia figure, a different one for each.
- [ ] Duskfang's walk: "the C on the wolf is still and doesnt move, same for the spines on to top view on north and south." Rule: anything we add to a figure (a mark, hackles, a badge, a shield) must ride on the body through the walk, found again on each step, never pasted at one fixed place; prove it by listing its position over the eight steps.
- [ ] The Vanguard's four views: "the sword looks right but the animation is a little different. hes not swinging his arm enough like he is in the other animation. facing south he might be pumping his arm his a touch to much, but i might be over critical as well." Rule: a held weapon swings with the whole arm about as far in every view.
- [ ] The Grey Foreman on the stone golem: "the pick doesnt look like it belongs in his hands. wrong concept for the wrong monster." Rule: a tool is only given to a figure whose hands already grip one (the haft through the fist); he is a man-shaped dead quarry worker, not a boulder; after this many rounds show two ideas and let him pick.

## 2026-12-25 (night), figures stood on Tibia bases: Jay's answers

- [x] The Vanguard's arm swing: "approve oa2-vanguard-arm-swing". The Grey Foreman's two ideas: "approve pl4-grey-foreman-two-ideas" (no letter; taken as A, the burly ganger). The Keep Warden: "approve pl4-keep-warden-on-tibia-figure".
- [ ] Duskfang's walk: "there is a weird white box thats covering east and wests face and neck area. other than that beautiful. this is one of our better looking monsters." Rule: never lay a colour into a fixed box; a paler patch is the coat's own next shades, follows the body's edge on every step, and is nowhere near white.
- [ ] The Drowned Warden on a Tibia figure: "to similar with just a recolor." The Hornguard: "same as last answer." Rule: the base lends the pose, the camera and the proportions, nothing a player would recognise. The outline must change: our own head or helm, our own armour or clothing, our own weapon. Test before he sees it: fill both figures in solid black side by side (`outline_pair_working.png`, as `art/sketches/pl4_drowned_east.py` writes); if the two outlines are nearly the same it is a recolour and goes back. That pair stays on the working sheet, never on his.
- [ ] Samples: "for sample artwork why am i receiving 4 drawings? one will be enough. that should save a ton of usage". Rule: one standing picture facing east, then stop; other views and the walk only after his yes.
- 2026-12-26, the reed rod's shot: "the reed is almost seen as an arrow. it needs to be something else." Rule: only bows and crossbows shoot long straight shafts; a wand or rod sends something that could not be an arrow.
- 2026-12-26, Ironpurse: "the ball and chain looks strange. he can have the strongbox secure on his back and maybe an axe or dagger instead to look tough."
- 2026-12-26, the Hornguard with shield and mace: "its to busy, i cant tell what im looking at." Rule: at game size a figure is read in one glance: one big shape, one weapon, two or three colours.
- 2026-12-26, on monsters drawn over Tibia's figures (Q199): "im not stressing it. 99% of servers us full tibia stuff and have no issues. leave it as it is" They may be installed as drawn, no redraw before launch; their sheets stay in .local/creatures, never committed.
- 2026-12-26, the Hornguard made simpler: "this is still weird and messy. i dont know what im looking at. i see the head, the body, a foot, and a shield. a disconnected arm thats maybe holding a mace? its messy." Rule: every arm joins a shoulder and ends in a hand, every weapon passes through a fist, both legs show. Take a base whose build already suits the figure and leave its anatomy alone; change only what it wears and carries.

## 2026-12-25 (night), Floor 1's samples: Jay's answers

- [x] Approved as one east picture each: Patrolman Teodric, the Iron Shade, the Drowned Warden with his anchor, the Deep Sentinel. Also the Keep Warden's walk, the Grey Foreman's views and walk, Duskfang without the box.
- [ ] Ironpurse: "the ball and chain looks strange. he can have the strongbox secure on his back and maybe an axe or dagger instead to look tough." Rule: a weapon is something a player knows at a glance; a clever prop (a coin sack on a chain) reads as strange.
- [ ] The Hornguard with shield, cloak and mace: "its to busy, i cant tell what im looking at." Rule: judge at game size first. One glance must say what he is: two main colours in large areas, one mark at most on a shield, the body and legs showing, a weapon held clear of the body.

## 2026-12-26 (Ironpurse approved, the Hornguard sent back a third time)
- Ironpurse with the strapped box and the axe: "approve pl4-ironpurse-axe-east".
- The Hornguard, simple picture on the big base: "this is still weird and messy. i dont know what im looking at. i see the head, the body, a foot, and a shield. a disconnected arm thats maybe holding a mace? its messy."
- What follows from it (the lead's reading, not Jay's words): before a figure goes to Jay, each part must be nameable at game size (head, two arms, two legs, shield, weapon in a hand), and a fresh helper who has never seen it is asked "what is this?". Scattered single pixels read as noise: a small figure is drawn in flat areas of two or three tones. The Hornguard became a human-sized garrison soldier, not a big figure.

## 2026-12-26, the Floor 1 spell samples: Jay's answers

- [x] Approved: what the wand, bow, crossbow and thrown spear shoot; Double Nock; Sundering Bolt; the Mystic's Bloomburst, Rejuvenate, Winter's Breath and Worldroot (round two).
- [ ] The rod's shot: "the reed is almost seen as an arrow. it needs to be something else." Rule: a caster's shot is never long and straight; nothing a rod or wand throws may be mistakable for an arrow.
- [ ] Rending Blow (the serrated bar with four fangs coming down): "the animation is a little strange. it almost looks like a crown is being dropped on the target." Rule: nothing shaped like an object falls onto the target; a melee strike starts from the Vanguard's side and travels through the body. No bar, no row of points. It must not go back to the plain red and grey slash he is tired of.

## 2026-12-26 (Jay's answers on the page: riders, Floor 1 walks, the Hornguard)
- Patrolman Teodric and the Drowned Warden, four views and walk: "approve" (both).
- All classes on the pony: "the west and north drawing look ok. east and south the rider needs to be re-positioned. it looks funny. also i approve the walk animation for now, but i would really like to see it in game."
- Ironpurse, four views and walk: "the shovel (i know you said axe but it looks more like a shovel. turn it into a battle axe) is not in any hand. it needs to be decided if its one handed or two. also the strong box needs to be secured in the same position across all 4 drawings." (The lead decided: two-handed, double-bitted.)
- The Deep Sentinel: "looks cool but the thing in its hand needs to look like hes grasping it. also its not in the south drawing at all."
- The Iron Shade: "this can look a touch cooler. animate the lighting and the neck piece."
- The Hornguard, human-sized soldier: "this needs a total rework. scrap everything we have and draw it fresh with a different concept."
- What follows (my reading): a held thing must show the fist closed round it with the thing showing on both sides of the fist, in every view; a thing a figure carries (a box, a pack) sits in one fixed place on the body in all four views; a weapon head must be far wider than its haft or it reads as a shovel; a rider sits with hips on the saddle and head above the hips.

## 2026-12-26 (afternoon): Jay's answers on the page

Spells
- [x] Approved: Rending Blow (second try), Tracker's Mark, Snare, Scatter Shot, Verdant Surge, Springtide, Sapdrain, Barkskin. Recoil Shot too: "if its just the arrow hes firing thats fine" (it is).
- [ ] Thornfield: "better but still weak. make it look sharper (literally more pointy) and tighten up your recommendation."
- [ ] Bramble Patch: "try your recommendation. im not a fan of how this looks currently. after seeing your improvement we will decide if we will go back to the original art that was made for it or keep what we have."
- [ ] Heart of Cinders: "let it build to the point it explodes and give it a bit more of a pop for the explosion."
- [ ] Eye of the Tempest: "instead of the purple clouds that look a little foreign, use tibias natural storm cloud for spells, make the lighting all match the same color from that storm cloud and i think this will probably be one of my favorite spells lol."
- [ ] The rod's shot (moss clod): "this can still be misread as an arrow. lets make it like a poison cloud or something that is not arrow like."

Floors 1 and 2
- [x] Approved: Ironpurse with the battle axe (four views), the red dun pony.
- [ ] Iron Shade: "the lighting moving around it is enough. you can make the neck be still. that looks strange. but if you could make the lightning around it orbit it, or move all around the body that would be cool."
- [ ] Deep Sentinel: "on the west view and north view the arm looks broken. south view is the best."
- [ ] Sunscale's body: "compar this body to similar dead tibia bodys. is it right? if so ll take it. but it kinda looks like it still standing, just compressed. not dead."
- [ ] Vanguard on the pony, east and south: "worse. you slide him the wrong direction. examine the picture for correctness and that it matches the horse and rider on the tibia horse."
- [ ] Star-metal weapons: "keep this page you have created as a back up. if i dont like anything else we will revert to this. but i think this idea could be improved upon. with each ascension level it should apply a "skin" to the weapon. similar to how when you upgrade a gun in call of duty black ops. still same shape, but looks way cooler. each upgrade of ascension level can be tied to a certain color scheme"

Premium shop (rules for everything sold)
- [ ] "all premium outfits are going to need live motion as well. something moving to captivate peoples attention." "the outfit should fit one of four categories. it makes the player feel tougher, cooler, a gag skin or funny, or pretty. but all premium skins should have something moving or flashing. lights that rise in brightness and fall, or physical motion for attracting attention."
- [ ] Wings, all three: "its ok, id give it a 7/10. but i dont think i would pay for this or really think much of it if i saw a player with any of the wings that were presented. ... it just doesnt feel premium or special enough. it would be fine if it was in game cosmetic that could be earned"
- [ ] Tack, all three: "all of the horses have the wrong throat. we need to delete this image so this doesnt happen again. these concepts are nice but need more detail. also it will require live motion for people to pay for it. a flag that waves off the purple horse, christmas lights that change color and flash, idk what can be done with the armor. maybe that ones good as is and will be a cheaper price."
- [ ] Emberstag: "LOVE IT nice job. make its horns with small moving fire."
- [ ] Trail of sparks: "looks like a mix of sparks and gold falling out of his pocket lol. it needs to be more flashy."
- [ ] Trail of petals: "this is very close, can you make them look more like pedals? there should be a distinction between trails and footprints. if this is a trail it should look like some of them are coming from higher and falling down as well. (even though there will be a distinction, only one will be able to be equip at a time. make sure this is something players see and know when making purchases."
- [ ] Level-up pillar: "the level pillar is super behind him. it also need to follow the angle of the player. it should start directly from the feet, cover the whole player for a brief second and then fade out in cool sparks."
- [ ] Level-up coins: "weakkkk. MAKE IT RAINNN. players should feel rich when they get there level. the actual in game images of coins, we can experiment keeping it all gold, and making it multi color's between gold, plat, and crystal coins."
- [ ] Petal finisher: "looks cool but i have to see something dying and then this happening to judge" (so every finisher is shown with a monster dying)
- [ ] Snow aura: "good start, make it look more like snow flakes or snow crystals and clumps of snow like you have."
- [ ] Gold aura: "try again on this, dont have words but it looks off."
- [ ] Firefly aura: "this looks like bugs. i know they are fireflies but it doesnt give any wonderous feel. instead it makes me feel like my character is poisoned, sick, or stinks."
- [ ] Ember aura: "needs to rise a little higher and the fire looks lame."

Walks and once-a-season monsters (same afternoon)
- [x] Approved: the Horned Grazer's views and walk, the grulla pony, the Heron King.
- [ ] Hornwater Steer's walk: "the nose is cut off on the walk for facing east. the neck is moving in a different rhythm than the body and it makes it looks broken."
- [ ] Chime Hart's walk: "this one is out of sync too. it looks broken when it walks."
- [ ] Crowned Calf: "the fluffy spikes on its back make it look unridable. im sure that will be going through the player when mounted."
- [ ] The Watchman: "i like it a lot, but make sure it looks like it belongs in the game."
- [ ] The Walking Cairn: "looks ok but looks like its from a different game."
- [ ] Thimble: "make thimbles hat on its head. also more detail. it looks drawn kinda."
- [ ] Mattock: "not bad but needs to be detailed more. having a hard time telling which way its head is facing and what the pack is."
- [ ] The Glass Fox: "doesnt match the rest of the game. i love the idea though."

Six answers, 26 December, about 16:00
- [x] Weapon skins (Hearthguard Sword row), direction loved, one change: "loving it up to the last upgrade, ascension 4. i feel like that is much more basic look than the rest. it either needs to be upgrade or set it as the tier 1 upgrade." (Lead's call between his two: Crownfire becomes level 1, then Verdigris, Cinderseam, Stormvein last.)
- [ ] Mass Mend: "it should at least do something health related. a big green health mark pops up or something along those lines."
- [x] Shop page: "WOW yes, i love this concept. ... as we put live character art in, it should look much better. we should also do some kinda if native tibia background to it as well."
- [ ] Aurora wings: "much better, they need to be at the players back at all times though. its slightly off. this color is what i was going for. lets cut the heavy sparkle fall, that will let player still get a trail or foot step path." (So no wing, aura or outfit sheds things over the ground a trail uses.)
- [ ] Midwinter pony lights: "yes!! give it a santa hat as well and make the eyes normal."
- [ ] War barding: "turn down the shine. the effect should only happen like once ever 15-20 seconds maybe."

Forty-five answers, 26 December, about 18:05
- [x] Approved: spells-sample-mystic-vinewall-2, spells-sample-mystic-thornfield-2, spells-sample-mystic-mass-mend-2, spells-sample-mystic-bramble-patch-2, spells-sample-arcanist-heart-of-cinders-2, spells-ranks-ranger-scatter-shot, sh5-wings-aurora-2, sh5-tack-parade-2, sh5-tack-festival-3, sh5-tack-barding-3, sh5-outfit-starweaver-live, sh5-outfit-snowman-live, sh5-emberstag-fire, pl4-ironpurse-axe-walk, pl4-iron-shade-orbit-films, ai2-watchman-east-3, ai2-walking-cairn-east-2.
- [ ] wa-skins-twelve-weapons: "do one more pass and try to refine detail a bit more. with some of the color schemes its hard to track what the weapon is."
- [ ] spells-sample-arcanist-eye-of-the-tempest-2: "make the lightning last a little longer and its good to go. i love the visuals."
- [ ] sh5-outfit-gilded-duelist-live: "im seeing an outline of where the feather and cape are suppose to be. also does the face look tibian? did we hold to the rules we were suppose to? if so cool, just checking."
- [ ] sh5-outfit-ashen-knight-live: "loving everything except the helmet? i dont have words why, it just throws the outfit off for me."
- [ ] sh5-moonpelt-wolf-east: "check the back legs on the wolf, it looks off to me. the deer looks cool but can be detailed more."
- [ ] sh5-fx-trail-sparks-2: "not quite. im sorry im not an artist and dont have words to fix it."
- [ ] sh5-fx-trail-petals-2: "pedals are falling from to high. also the trail is to thick. it should be calmed down just a bit."
- [ ] sh5-fx-trail-frost: "can we do cooler? make the footstep look like ice is engulfing the foot and slowly melts towards the end? again not an artist and not sure whats possible here."
- [ ] sh5-fx-lvl-rain-mix: "loving it. use the image of real in game currency instead of drawn coins. or make the drawn coins look as close to the in game currency as possible."
- [ ] sh5-fx-lvl-pillar-2: "to aggressive and not "magnificent" enough. i wouldnt pay for that."
- [ ] sh5-fx-fin-petals-2: "for the finishers, having a hard time wrapping my head around it. please add the bloom of petals in game and show me it on an actual monster in game"
- [ ] sh5-fx-aura-wisps: "this should be called spirit wisps. instead of simple orbs try to make it look nicer."
- [ ] sh5-fx-aura-snow-2: "i would have to see it in game. it looks like its to big and needs to be condensed more around the player"
- [ ] sh5-fx-aura-gold-2: "sorry this one looks lame."
- [ ] sh5-fx-aura-embers-2: "coolish, but not enough to charge money."
- [ ] pl4-deep-sentinel-arm-west-north: "arm is still broken looking west and north."
- [ ] pl19-sample-rod-spore-puff: "much better!! now refine it and make it look a little nicer."
- [ ] hl9-sunscale-corpse-2: "lmfaoo. not quite. again look at a tibian dead body, a hydra, hell hound, or dragon. make the corpse look similar. it will need multi frames for it rotting away as well."
- [ ] hl18-vanguard-reseat-2: "this damn horse is killing me. no that is still wrong. i dont have words for what it is, but it does not look like the tibia person riding the tibia horse."
- [ ] hl10-red-dun-pony-views-walk: "the neck is out of sync with the body and looks broken as it walking. the north drawing has a gap in the neck?"
- [ ] hl10-hornwater-steer-walk-2: "there is still something happening at the neck/body line. its twitching or doing weird."
- [ ] hl10-grulla-pony-views-walk: "same issue as the last horse."
- [ ] hl10-crowned-calf-east-2: "the mount looks right, the person riding does not again. if i guessed its the angle it was drawn at? make sure all rules were followed."
- [ ] hl10-chime-hart-walk-2: "i sent a pic, im getting another deer popping up in the last fram of some of the walks. i can see it in your cut up images of the walk."
- [ ] ai2-thimble-east-2: "much closer, define the quills more, and remove the pixels under the mouth/nose."
- [ ] ai2-mattock-east-2: "doesnt have enough detail."
- [ ] ai2-heron-king-views-walk: "does it look like it belongs? the art style almost looks different to me."
- [ ] ai2-glass-fox-east-2: "still looks like something from a different game."
(The Gilded Duelist's note came without a name; the lead matched it by its place in his list and its feather and cape. The Chime Hart picture he sent: `.local/review/jay_notes/chime_hart_second_deer_2026-12-26.png`, a piece of another frame at the left edge.)

### 26 December 2026, late evening (17 answers)

- [x] Weapon skins, all twelve (typed under the Glass Fox, meant for the skins). Order is now 1 Verdigris, 2 Crownfire, 3 Stormvein, 4 Cinderseam. Approved: no drawing changes: "sorry i keep switch the tiers. make 2nd tier the new 1st tier. and swap 3rd tier and 4th tier. all weapons look good with the ascension skins. nothing needs rework."
- [ ] Shield Bash: "there should be a shield that pops up that surges forward or something along those lines. not a fan of it currently."
- [x] Second Wind: "approve"
- [ ] Rally Cry: "its to brief. the flag needs to present about 1 second longer."
- [x] Crescent Cut: "approve"
- [ ] Recoil Shot's bolt: "it looks like thors hammer flying through the air lol. please try again."
- [x] Keen Sight: "approve"
- [x] Field Dressing: "approve"
- [x] Purify: "approve"
- [x] Hailshards: "approve"
- [x] Dewfall: "approve"
- [x] Mending Spark: "approve"
- [x] Mana Ward: keeps the game's own look, our drawing is dropped: "no need to add an effect for this spell. this is tibias native spell utamo vita."
- [ ] Forked Arc: "the lightning looks ok, but the initial launch is a little weird."
- [x] Cinder Burst: "approve"
- [ ] Aurora wings, west walk: placement only, not one pixel of the wings redrawn: "everything looks good minute the west walk. the wings are slightly off on that one. they look amazing though, please dont change them other than placement."
- [ ] Parade tack on the Fell Pony: "the upper body looks weirdly stiff. the south drawing still has a gap at the neck."

### 26 December 2026, 22:00 (30 answers)

- [x] Starweaver: "approve"
- [x] Snowman Suit, four views: "approve"
- [ ] Gilded Duelist: "the outfit is much better but the flash of the sword needs to calm down some, the cape is still kinda broken, and the face is really off. it doesnt look like a tibia face."
- [x] Ashen Knight: the closed helmet: "approve. i like the one with the closed helmet the best."
- [x] Moonpelt Wolf, east: "approve"
- [x] Storm footprints: "approve"
- [ ] Petal trail: "make it a bit more feminine or maybe like samurai feeling. i dont like the big cluster of flowers, gap, then big cluster."
- [ ] Ice footprints: "love the effect, keep it the way it is. but match up the foot step and inital foot print happening a bit better maybe. something about the start of it looks off."
- [ ] Golden rise: "its still weak. maybe this idea might not work. try one more time to clean it up."
- [x] Mixed coin rain: "approve"
- [x] All-gold rain: dropped: "going with the multi coin rain instead."
- [x] Finishers of petals and of glass: both dropped (lead's reading): "really not sure if this idea is going to work. the game leaves behind corpses. so the bust of flowers or breaking of glass from the creature when it was a live to it laying on the floor dead looks odd."
- [x] Lightning finisher: "this one actually works better, it looks like its striking it dead."
- [ ] Sunwheel aura: "is the character at to far of a 45 tilt? if not then please correct me. but the circle looks off underneath him."
- [x] Spirit wisps: "approve"
- [ ] Snow aura: must follow the walker: "you hit the nail on the head. fix it please."
- [x] Phoenix feather: dropped: "good thought but it looks really weird just circling the player. going to have to say no."
- [ ] Emberstag's walk: "the upper body is way to stiff. and leg motion is almost to shallow. its taking really little steps."
- [x] Emberstag, four views: "approve"
- [x] Emberstag's coat: "approve"
- [ ] Deep Sentinel: "done fighting this battle, remove this monster or try to draw it again from scratch."
- [ ] The rod's shot: "it looks to cartoony and not tough enough."
- [ ] Sunscale's body: "that doesnt match how it looks when it was alive does it? it doesnt have to be exact but i think the anatomy is wrong."
- [ ] Red dun pony's walk: "the legs still look a little funny while walking."
- [x] Hornwater Steer's walk: "approve"
- [ ] Grulla pony's walk: "almost something is happening with the legs when its walking. i see a hard line."
- [ ] Crowned Calf and its rider: "i think the mount looks ok besides the reign almost going into its eye lol. but why does the character look so awkward? am i fighting a battle of just how you are drawing the character on the mount and when we import it, it will clean up and look proper? somethings going on with it"
- [ ] Chime Hart's walk: "same hard line appearing at the chest as it walks."
- [ ] Unrelieved Watchman: "we have stopped following the art directions. almost every drawing is looking at the camera instead a side view of it facing the proper way."
- [ ] Walking Cairn: "same as last answer."
(Tilt measured for the sunwheel question: our Vanguard leans 40 degrees facing east, five Tibia outfits 42 to 45. The figure is right, the circle is wrong.)

### 26 December 2026, 22:35

- [ ] Aurora wings, west: "that still not at is back. it looks like its floating away from his back."
- [x] Gilded Duelist: "approve (face still looks a little off to me. when drawing all 4 directions just give it an extra scan and make sure its right)"
- [x] Ashen Knight, four views: "approve. dont forget to put the cool fire and effects that go with his armor."
- [ ] Moonpelt Wolf, four views: "the moon needs to be centered on the blue thing in all frames"
- [x] Cherry blossom trail (his "recommendation": a second, fainter line of petals): "approve. i also want your recommendation applied."
- [x] Ice footprints: "approve"
- [x] Golden rise: "approve"
- [ ] Falling star finisher: "i like it but thats a very cartoony look."
- [ ] Lightning finisher: "same as last one. this ones not to bad though"
- [x] Falling sword finisher: "approve"
- [x] Sunwheel aura: "approve"
- [x] Emberstag's walk: "approve. this is my favorite mount so far."
- [ ] Chime Hart's walk, and every locked mount: "all mounts that you did the "body lock" on have a weird thing going on with the legs. at the furthest point of extension a weird line in popping up between the legs and body or hard line i should say. the walk also looks choppy and not smooth. i may be overcritical again. please show me the tibia horse walking with ours."
- [ ] Fell Pony's walk: "for all horses the legs are still messed up. its choppy, and there is a line almost seperating the leg from the body as it walks."
- [ ] Grulla pony's walk: "for all horses the legs are still messed up. its choppy, and there is a line almost seperating the leg from the body as it walks."
- [ ] Red dun pony's walk: "for all horses the legs are still messed up. its choppy, and there is a line almost seperating the leg from the body as it walks."
- [ ] The three tack sets, walking: "for all horses the legs are still messed up. its choppy, and there is a line almost seperating the leg from the body as it walks."

### 27 December 2026, morning (33 answers)

- [x] Truesight Arrow: "approve"
- [x] Tailwind: "approve"
- [x] Repulse: "approve"
- [ ] Rapid Volley: "arrow is to basic, there are no tail feathers on it either."
- [ ] Mercy Shot: "im pretty sure this arrow is a pre existing arrow in tibia already? if its not, then i accept this spell"
- [x] Lance Shot: "approve"
- [x] Intimidate: "approve"
- [ ] Eagle Eye: "pretty sure i already accepted this artwork with just an eye?"
- [ ] Disengage: "change to hawks retreat to match the hawk theme of the other movement spell. use a similar animation as hawks path, just have the feathers pushing the character backwards instead."
- [x] Caltrops: "approve"
- [x] Battle Hymn: "approve"
- [x] Arcane Empower: "approve"
- [ ] Falling star finisher: "it needs to happen a little quicker, that way the rock is striking about the time of death. im not sure if its possible but maybe for those who have finishers activated, could we delay the monster falling over by about a half second to second to give time for the animation to hit at the right time? if this is to big of a task i totally understand and we can just play with the animation speed."
- [ ] Lightning finisher: "same thing here, the body is already on the ground as the animation is beginning."
- [x] Star ring aura: "approve"
- [x] The rod's thorn seed: "approve (tighten up with your recommendation please)"
- [ ] Mesa Wyrmling's body: "corpse art needs to be compared to tibia corpse art. this isnt close."
- [ ] Arcanist riding: "our rider needs to be slide back a few pixels. the horses red reign needs to connect at the red on its nose."
- [x] Shield Bash: "approve"
- [ ] Recoil Shot: "the rangers spells should be either a full arrow set or full bolt set. it shouldnt switch between them just because."
- [ ] Rally Cry: "make the flag a little bigger, not a lot. and there are two rectangles flashing under the vanguards left foot."
- [x] Hawk's Path: "approve"
- [ ] Forked Arc: "the lightning dart looks super weird with the current spell logic. i think forked lightning should be a different and strike an area around the dart. that way it gives the dart purpose."
- [x] Blink: "approve"
- [ ] Night sky wings: "to close to the aurora wings. it needs to more of a midnight feel with smaller stars. i also agree that there are to many"
- [ ] Aurora wings, west: "i sent a picture. you may have it correct but it still looks off to me. can i see the wings more at the place i circled in the picture?"
- [ ] Starweaver, four views: "face looks wrong. it also looks like more time could be taken on this outfit and it could be detailed more. it looks like from this point forward we may have stopped following the art rules? at least when it comes to the faces."
- [ ] Vanguard riding the Crowned Calf: "approved the crowned calf. the course needs to slide back a few pixels like i said above and maybe rise up one or two."
- [ ] Fell Pony's walk, east: "steps looks great, our horse has a weird pixel clump at the bottom of the foot on the right side."
- [x] Unrelieved Watchman, east: "approve"
- [x] Thimble and Mattock: "scrap these ideas. i dont like it"
- [ ] Heron King, east: "looks good art wise but its turned weird. i approve the artwork"
- [ ] Glass Fox, east: "why is it drawn sitting? is this a monster or is this a decoration for a house?"
(His Aurora picture: `.local/review/jay_notes/aurora_west_circle_2026-12-27.png`; the circle is on the middle of his back, about 6 game pixels in front of where the wings now join. "the course" is read as "the horseman", his rider.)

## 27 December 2026, second set (8 answers; he is still going through the page)

- [x] Rally Cry, larger flag: "approve"
- [x] Hawk's Retreat: "approve"
- [x] The Ranger's arrow family, all but Snare: "approve (only spell not approved is snare. i agree this still needs work. i suggest changing the spell snare for "pinning shot" that way its just another arrow animation instead of having to draw a trap to tibia specs.)"
- [ ] Forked Arc: "changing forked lightning to arc bolt. tighten up the bolt and make it look more electric. it doesnt have to have an arrow head."
- [ ] Falling star finisher, timing accepted, look still to tighten: "agreed with your recommendation. i dont have words for how to tighten up the animation. the timing is much better"
- [x] Lightning bolt finisher, timed: "approve"
- [ ] Midnight wings, east: "still not quite. the color is right but the shape of the wings are off for the midnight wings. try again please. i would say make them more like the original shape, but i do like the dramatic flare you tried to give them. so if you could please mix it."
- [ ] Aurora wings, west: "much closer. the wing thats closest to us needs to move a little closer to the other wing by maybe a pixel or a few. im not concerned about the cape, neither will most other people. i do notice on the new wings you drew, they arent as detailed in connecting to the back. if you could please fix that as well please."

## 27 December 2026, third set (9 answers)

- [ ] Starweaver, east, the redraw: "somethings going on with this artwork from this point on the page and lower? i feel like i already approved the old drawing and just needed the face to make sure it matched tibia faces. this is a total redraw."
- [ ] Gilded Duelist, four views: "something super funky happened here. it was looking good and i had approved the outfit, but the face was off. now we have 2 faces and the outfit looks like it may have been changed as well."
- [x] Mesa Wyrmling's body: "approve"
- [x] Sunscale's body: "approve"
- [ ] Riders sat further back: "let me see all three mounts walking side by side please. i think the horse is still off. i can let it go if it looks close enough at game size and walking."
- [x] Heron King, east: "approve"
- [x] Glass Fox, east: "approve"
- [x] Frostpelt Hunter, east: "approve"
- [x] Moonpelt Wolf, four standing views: "approve"
(His Duelist picture: `.local/review/jay_notes/duelist_two_faces_2026-12-27.png`, the south view: the brown lump of hair and beard beside the face reads as a second face. The lead compared the files: the Starweaver was drawn from nothing; the Duelist's west view had 646 pixels changed, hat, plume and cape included, while his item said nothing else was touched.)

## 27 December 2026, fourth set (6 answers)

- [x] Pinning Shot: "approve"
- [x] Arc Bolt: "approve"
- [x] Falling star finisher, redrawn: "approve"
- [ ] Midnight wings, east: "getting much better. take there size down just a little and can i see the gif with the stars sparkling on them. or what it would look like in game?"
- [ ] Aurora wings, west: "i pasted two pictures for the aurora wings. its getting worse not better. the placement of the second image is more right, but it doesnt connect to the back smooth and has hard lines and edges. it needs to be more smooth like the first image, just directly on his back, covering some or all of the cape." (His pictures: `.local/review/jay_notes/aurora_west_smooth_2026-12-27.png`, the first, whose smoothness he wants; `aurora_west_placement_2026-12-27.png`, the second, whose place he wants.)
- [ ] Starweaver's face: "im getting pissed. at this point on the approval page everything starts going to hell. we had the facework down for people at one point and we were just trying to create some cool outfits. why in the hell am i getting faces from totally different games. im tired of wasting usage when this is something weve already been through. i need an explaination as to whats happening before continuing." What the lead found: he approved the people's head on 2026-12-07 and it is stored in `art/heads/library.py`; the townspeople use it, no shop outfit ever did. The shop faces were drawn by eye, and the lead's own note of 26 December asked for a mouth line, against his rule of 23 December that no face has a mouth. The face check compared skin colours, not the build of the face, so it said "no fault".
- [ ] The face, his order: "no what were going to do is get the face back down. take a human npc from tibia and remove everything except their face. record every rule you can about facial construction from all sides and lets make sure this doesnt happen again. that was a ton of wasted drawings. once we have the face 100% add the starweaver and other outfits back in. make sure they are detailed." Rules: `art/FACE_RULES.md`. No shop outfit is drawn until he has approved the face.

## 27 December 2026, fifth set (6 answers)

- [x] The one face: "looking great. you nailed the tibia noble look, now copy the tibian citizen as well so we have options. this noble look is approved." The approved head is "noble" in `art/heads/face.py`, frozen; "citizen" comes as the second.
- [ ] Moonpelt Wolf's walk: "the moon jumps as the wolf walks. other than that accepted." Rule: a mark on a moving animal rides with the cloth it is on, one step at a time, and never jumps.
- [ ] Riders walking: "tibias horses mane, tail, reigns, and head are all alive looking and moving. ours is still. the crowned calf looks good on its walk and motion. approved on it" The Crowned Calf's walk is approved. Rule: a walking mount is alive all over: the mane, the tail, the reins and the head move, not only the legs.
- [x] Wyrmling's and Sunscale's rotting stages: "approve"
- [x] The Watchman, south, west and north: "approve"
- [x] The Heron King, south, west and north: "approve"

## 27 December 2026, sixth set (7 answers)

- [ ] The horse: "done fighting with the horse. weve successful made other mounts. scrap our horse, recolor the tibia horse and maybe do a bit of work to it and then we will add our horse skin ideas (christmas lights, armor, etc) to the tibian horse." Our Fell Pony is dropped, all its coats and tack with it. The horse is Tibia's, recoloured and worked on; its picture files stay out of git, as Q199 says for the monsters.
- [ ] Moonpelt Wolf's walk: "upon seeing the tibian horses animation, this needs to have more life to it. the tail can move, head can sway" Rule for every mount: before its walk goes on the page, the head, tail and loose parts are measured moving beside Tibia's horse.
- [ ] Heron King's walk: "more motion. the head can bobble more like a real birds. look at the range of motion on the flemingos walk of its head bobbling and mimic it."
- [x] Midnight wings, east: "approve (just make sure all wing sizes are uniform except for a few exceptions well make)" Rule: every pair of wings is one size; an exception is his to make, never ours.
- [x] Aurora wings, west: "approve"
- [x] The citizen head: "approve" (frozen with the noble)
- [x] The Watchman's walk, east: "approve"

## 27 December 2026, seventh set (4 answers)

- [ ] Starweaver, noble face, east and south: "beautiful job with the face. im going to use this opportunity to push the artwork. i love the design we currently have, but can we animate it so its more flashy/showy." The design and the face stay; the motion is added on top.
- [ ] Moonpelt Wolf's walk: "the tail is right, the head is bobbling like a horse. wolves heads dont move like that." Rule: motion is measured against the same KIND of animal. A wolf carries its head low and level; only a horse nods, only a bird bobs.
- [x] Tibia's horse in our colours: "approve"
- [x] The Watchman's walks, all four directions: "approve"
- [x] Heron King's walk, east, with the head-bob: "Yes, approve the Heron"

## 28 December 2026, the night's shop art (36 answers)

- [ ] **First in line, every silly skin:** "all of the silly skins are on a 45 slant for some reason. they arent drawn with their feet to the ground. make sure this is fixed. so as i send approvals, it will be priority that they are drawn facing the proper directions and with their feet to the ground." What the lead found: `art/shopskins/kit.py` turned the whole figure 35 degrees, from the lead's own rule in `art/CLAUDE.md` that figures lean "about 45 degrees". (Corrected 2026-12-29: these words are about those four objects only. The lead made them a rule for people too, which was wrong; Tibia's people lean.)
- His meaning of a word: "denied = i didnt like it and dont want to pursue it."
- [x] Silly skin: Walking Chest: "approve"
- [x] Silly skin: Rubber Duck: "approve"
- [x] Silly skin: Bedsheet Ghost: "approve"
- [x] Silly skin: Barrel: "approve"
- [ ] Bee Costume, dropped for good: "denied"
- [ ] Kitchen Knight, dropped for good: "denied"
- [ ] Mushroom, dropped for good: "denied"
- [ ] Magmavein wings: "with it called magma vein wings you can do a lot better. lets go for a darks wing color with channels of glowing "Magma veins" through it"
- [ ] Leaf-fall wings: "thanks for your words, yes it looks more like a banded fan rather than wings. can we use a bunch of clustered leaves to build the wings with the leaves falling like they are now? they need to be modeled more like wings though"
- [ ] Gravecloth wings: "they look clumped together. i cant see much from the second wing. i do notice the feathers dancing at the bottom signaling that there is another wing there, but can we try it again? i love the color scheme and concept"
- [ ] Glasswing wings: "this one looks kinda like a fan too. i see the moth shape on the first wing, but i think the peaking of the second wing throws off the shape and disfigures the wings some."
- [ ] Starweaver, moving: "yep to busy, the 6 stars connecting is to much. i also think the shooting star towards the end is a bit much as well. i think the light twinkle that happens as the orbiting sparks pop out if good, the orbiting sparks are good, and if we can borrow the effect at the end as the  6 connected stars die. i would like to put that on the orbiting sparks towards the end as they are disappearing"
- [ ] Gilded Duelist, noble face: "looks good except the feather, there a time at the base of the feather as it waves that it has a flat red line thats super visable. if we could blend it just a touch better. also the cape is waving, but there is a part of the cape that is left behind. can we map the flowing cape one solid piece that waves"
- [ ] Frostpelt Hunter, citizen face: "looks good, i see a single line coming off him in the gif. lets remove that. i also see blue lines dancing. if were going to have his outfit animated as well lets give it dark blue lines that get bright and fade. lets also give the hunter a small "breath" that is visable from him being cold if its possible. if not i will settle for the visual upgrade to the fur"
- [x] Moonpelt Wolf's walk, east: "approve"
- [x] Walk trail: ducklings: "approve"
- [x] Trail: molten prints: "approve"
- [x] Trail: flower prints: "approve"
- [x] Trail: comet: "approve"
- [x] Title frames: "approve (i like it but whats it for..?)"
- [x] Gravestones: "approve (these are easy and you did a good job. add a few more tough looking ones, some pretty ones, and some silly ones too.)"
- [ ] Fishing rods and bobbers: "i see you drew bobbers, but unless you built a different fishing system than what im use to, thats not how tibias fishing works. you just click your pole and use with, get the cross hairs and click on the water. you either got the fish or you didnt. did you build a new system?"
- [ ] Chat emblems: "im assuming small chat emblem is going to appear by a players name in chat when they talk. if so not bad, but you have to get things people want. most people want things that would be some sort of status symbol. im going to let you play with it and see what you come up with."
- [ ] Level-up: the rising Spire: "we can try once more. the quality of the tower needs to improve."
- [ ] Level-up: ring of banners: "everything needs to be centered around the player. also i fianlly got words to increase banner quality. find banners in tibia and make our banners look of similar quality. i need this to happen for the rally cry i think it is for the vanguard where he gets a flag or banner that pops up."
- [x] Finisher: scythe: "approve"
- [ ] Finisher: hawk, dropped for good: "denied"
- [x] Finisher: anvil: "approve"
- [x] Aura: snow crystals: "approve"
- [ ] Aura: rune ring: "are there any rune paintings in game? make sure it makes tibia quality and isnt cartoony. if it matches then i approve."
- [ ] Aura: rain cloud: "shift it to the right and make the rain stretch to his feet. you may need to make the could a little bigger"
- [ ] Aura: ring of blades: "needs refinement. this should look like tibia quality blades floating around him"
- [x] Horse: war armour, east: "approve"
- [ ] Horse: parade, east: "it should look like a show horse. it should be better decorated. and idk what the thing on top of its head is but remove it please."
- [ ] Horse: midwinter, east (approved once the hat moves): "looking great, make sure the santa hat moves around and i approve."
- [ ] Heron King's walk, all four: "north and south angles are totally off. north is pointing northwest and south is south west. copy the flamingos camera angle and draw it from there."

## 28 December 2026, second set (11 answers)

- Rule for everything sold in the premium shop: "we have to remember this is premium shop. so i want it as detailed as we can without over detailing if that makes sense."
- [ ] Walking Chest, upright: "ok, seeing it drawn proper, it needs more detail. i dont think anyone will pay for it looking like that. look at tibias treasure chests and then draw something silly based off that."
- [ ] Rubber Duck, upright: "going to give the duck, ghost, and barrel back to have another pass for detail. they look ok, but ghost is probably the best. but we have to remember this is premium shop. so i want it as detailed as we can without over detailing if that makes sense."
- [ ] Bedsheet Ghost, upright: "going to give the duck, ghost, and barrel back to have another pass for detail. they look ok, but ghost is probably the best. but we have to remember this is premium shop. so i want it as detailed as we can without over detailing if that makes sense."
- [ ] Barrel, upright: "going to give the duck, ghost, and barrel back to have another pass for detail. they look ok, but ghost is probably the best. but we have to remember this is premium shop. so i want it as detailed as we can without over detailing if that makes sense."
- [x] Starweaver, moving: "approve"
- [x] Gilded Duelist, noble face: "approve"
- [x] Frostpelt Hunter, citizen face: "approve (the rate the breathing can be slowed some)"
- [x] Moonpelt Wolf's walk, all four: "approve"
- [ ] Rally Cry's flag: "use a banner instead of a flag like from the level up"
- [ ] Level-up: the rising Spire: "much better. for the ending i would like it shatter i bit more dramatically"
- [x] Level-up: ring of banners: "approve"

## 2026-12-28 (night), Jay playing Ingy through the Proving

- [ ] **FIRST JOB, top of the list.** The bosses' danger mark (the orange fangs on the floor, effect 448, `art/effects/hand/boss_danger.txt`), seen under Bramblejaw's stomp: "i do not like this artwork for his attacks at all. i dont know what this is but that is top of the list for fable to do when the reset hits." It is the "leave this tile" warning of every boss, so one new drawing changes them all. What went wrong (the lead's reading of his picture): on a 3 by 3 stomp the fangs of neighbouring tiles run together into rows of loose orange triangles over the boss, the player and the names, and nothing says "this ground is about to be hit". Rules: it lies on the ground, seen from straight above; nine side by side read as ONE dangerous patch; it never hides the figure standing on it; a new player knows at a glance to step off, on light and dark floors. First ONE picture for his yes: the mark on a 3 by 3 under Bramblejaw at game size, beside today's. The safe mark (449) must still read as its opposite.

## 29 December 2026 (21 answers)

- **Jay on the rules:** "gonna get pissed tf off if i see another session of wasted art because the rules arent being followed. why are the rules that we have spent usage to build through trial and error not being followed and causing so much extra usage"
- [ ] Boss attacks: the new danger mark, NOT in the game yet (`sp3-boss-danger-mark`): "sorry not even close. there is no reason for bamblejaw to be throwing lava lol. instead lets give him a strike spell like something the vanguard uses."
- [ ] The Gilded Duelist stood upright (one east picture): your yes or no decides how three approved outfits are drawn (`sh5-outfit-gilded-duelist-upright`): "rules obviously werent followed here. not touching this artwork till it is."
- [x] Walking Chest, drawn new with detail (east) (`sh7d-walking-chest`): "approve"
- [x] Rubber Duck, detail pass (east) (`sh7d-rubber-duck`): "approve"
- [ ] Bedsheet Ghost, detail pass (east) (`sh7d-bedsheet-ghost`): "ill take the new color upgrade and detail, but remove the "patches" on the sheet. it looked better without them."
- [ ] Barrel, detail pass (east) (`sh7d-barrel`): "lmfaooo you gave him a spout penis. remove that please. the new visual upgrade is accepted though, it looks much better."
- [x] Magma Vein wings (east, standing): dark wings with channels of glowing magma (`sh5-wings-magmavein-2`): "approve"
- [x] Leaf-fall wings (east, standing): a real wing built of clustered leaves (`sh5-wings-leaf-fall-2`): "approve"
- [ ] Gravecloth wings (east, standing): the second wing set apart (`sh5-wings-gravecloth-2`): "the spacing is much better, make the secont wing the same color as the first, no need to change the color"
- [x] Glasswing wings (east, standing): the second wing cleaned up so the pair reads as one moth (`sh5-wings-glasswing-2`): "approve"
- [x] Rally Cry (Vanguard): a planted banner in place of the flag, NOT installed (`sh4-rally-banner`): "approve"
- [x] Shop level-up: the Spire rises, with a more dramatic shatter (`sh4-levelup-spire-3`): "approve"
- [ ] Shop gravestones: nine more (three tough, three pretty, three silly) (`sh4-gravestones-2`): "love all the ideas, just make it tibia quality. needs to look like its not imported from a different game"
- [ ] Shop chat emblems: eight status symbols, shown in chat lines (`sh4-chat-emblems-2`): "approve (add about 10-20 more. these can be semi cheap and easy to sell. remove the dragon head, that looks like a red horse head at chat size. make sure these actually work in game before creating any more though."
- [x] Shop aura: rune ring, redrawn beside Tibia's own rune drawings (`sh4-aura-rune-ring-2`): "approve"
- [x] Shop aura (a joke): your own rain cloud, moved over him (`sh4-aura-rain-cloud-2`): "approve"
- [x] Shop aura: ring of blades, redrawn as real swords that turn (`sh4-aura-blade-ring-2`): "approve"
- [x] Horse, War Armour: south, west and north (`hl27-horse-war-armour-views`): "approve"
- [ ] Horse, Parade: dressed as a show horse (east) (`hl26-horse-show-east`): "try once more. the colors are clashing hard."
- [x] Horse, Midwinter: the hat moves, and the other three directions (`hl24-horse-midwinter-hat-views`): "approve"
- [ ] Heron King: standing south and north, seen from above (`ai3-heron-king-true-ns`): "its drawn facing the right way but you did not copy the flamingos camera angle. so the drawing looks weird and hard to tell what happening."
- [ ] The upright Duelist's head: "no its not just the lean, look at the person face and head. its drawn sideways"
- On why: "not a simple oops. this is the third time. why is this break down continuing to happen? is it because you are giving direction oppose to me telling the session directly"
