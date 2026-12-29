# Art requests

Base Tibia sprites stand in for all of these until the real art arrives, so nothing here blocks the build.

## Who makes what (new workflow, Jay 2026-11-14)
- **Anything that moves or turns** (creatures, NPCs, outfits, mounts): **Claude makes it** with the Blender pipeline (`art/`), then sends Jay the sheet and walk loops to approve. Jay does not need to generate these; their Grok prompts below are kept only as design descriptions. Made so far: 26 approved (see `art/APPROVED.txt`); 13 monsters are already in the game (below).
- **Single still images**: item and spell icons are now **made by Claude** with the same pipeline (Jay, 2026-11-27: "your art is approved. it looks MUCH better than grok"; rules `art/ITEM_RULES.md`). A new item must never look like a Tibia item (rule I0); ordinary things keep a Tibia item. Grok is left for website art and concept sketches; the Grok prompts below are design descriptions only.

## In the game now, and the size of the rest (roadmap R22, 2026-11-24)
- **Working end to end:** Jay's approved monster sprites now show in the real client in place of the borrowed Tibia
  looks: rat, boar, mole, toad, wasp, snapper, thornsnap, shardling, wolf, grey alpha, ram, sproutling, Azhrakkar
  (`tools/make_creature_sheets.py`, put in at every start by `tools/install_effects.py`). Elites and minibosses borrow
  their ground's sprite. 18 spell effects were already ours.
- **Next step (needs one server change):** NPCs and player outfits. Many NPCs share one borrowed look today, so each of
  ours needs a new look number of its own, plus the client update in the friends' package at the same time.
  Approved and waiting for this: Bess, Corwin, the merchant, Pell, Vesper, the priest, the Registrar, the banker, Veyra,
  and the four class outfits.
- **2026-11-25 (task 6.5): ready to go in at the next restart.** The 9 approved NPCs and the 4 class outfits now have
  look numbers of their own (2001-2018, `NEW_LOOKS` in `tools/make_creature_sheets.py`; rules in `art/README.md`).
  NPCs wearing them: Vesper, Priest Odran, Registrar Maelis, Banker Tolliver, Merchant Wenna, Innkeeper Bess, Fisher
  Corwin, Guide Pell, Ascendant Veyra. Players get their class's outfit when they pick a class (older characters at
  their next login). Floors 2-10 priests and bankers and the second Hearthgate banker still wear borrowed looks.
- **2026-11-25: the Bounty Warden is redrawn** on the outfit body (`art/models/warden.py`): no hat any more (Vesper owns
  coat + hat), a crossbow on his back, grey beard, wanted poster, manacles. Sent to Jay for approval.
  Approved 2026-11-25 ("it looks good to me"): look 2019, Bounty Warden Cass.
- **2026-11-25: the other seven Floor 1 people redrawn** on the outfit body and sent to Jay together
  (`art/output/floor1_people_preview.png`): Guild Warden (banner staff), Quartermaster (crate of arrows on his back),
  Brannoch (wolf-pelt cap, bow on his back), Road Bandit (round hood, red scarf), Bandit Captain (three-cornered hat,
  sabre), Ruin Archer (skeleton with a bow), Ruin Sentinel (stone guard with a spear). All pass the checker.
  All seven approved 2026-11-25 ("huge improvement on everything. approved"): looks 2020-2022 (NPCs) and 2201-2204
  (monsters).
- **2026-11-25: outfit addons.** Outfits can now have Tibia's addon 1 and addon 2 (overlays, rules A1-A7 in
  `art/OUTFIT_RULES.md`). First pair for Jay's OK: the Vanguard's Crested Helm (addon 1) and Knight's Mantle (addon 2).
  Next: two addons each for the Ranger, Arcanist and Mystic, then quests that give them (roadmap 6.5c).
  Jay approved the Vanguard pair (2026-11-25: "Looks good to me"). Sent for his OK the same night: the Ranger's
  Hawk-Feather Hood and Huntsman's Horn, the Arcanist's Orbiting Runestones and Floating Grimoire, the Mystic's Antler
  Crown and Owl Companion.
  All six approved by Jay (2026-11-25: "Looks great to me"); they go in at the next restart.
- **Still to make:** 8 Floor 1 models in progress (archer, bandit, Brannoch, the captain, guild warden, quartermaster,
  sentinel, warden); about 90 Floors 2-10 monsters (perhaps 60 different bodies once shared bodies are counted) and
  about 45 kinds of NPC. At the pace so far (6-8 approved models a long session, including Jay's review), Floors 2-10
  are roughly 10-12 sessions of art, best done a floor at a time just before each floor opens.

## How to use this file (still images only)
New way (Jay, 2026-11-27): Grok's tiny 32x32 pixel art came back thin, pale and flat, so Grok now draws **big** and
`tools/grok_clean.py` does the pixel work (cuts out the drop shadow, shrinks to 32x32, flattens to a few colours,
lights it from the top-left, adds the dark outline).
1. Paste the **big-picture template** below into Grok, with the item description from the tables on the first line.
   One item per picture.
2. Save each picture with the item's file name (e.g. `wardens_signet.png`) in `ART_FOR_JAY\grok_in\`.
3. Tell Claude. Claude runs the clean-up and shows you `ART_FOR_JAY\grok_out\compare.png` (Grok's picture, the sprite
   at 4x, the sprite at real size). A picture with several items in it also works (`--split`), but one each is better.

**Big-picture template** (describe the *shape* on the first line: "a thick gold ring with a big square green stone on
top", not just "signet ring"):
> Item: [description].
> One single object, centred, on a plain flat grey background, filling about 70% of the image.
> Seen from above at a 3/4 angle, like a top-down old-school RPG.
> Bold, chunky, simple shape that is still recognisable when shrunk to a tiny 32x32 icon.
> Strong light from the top-left, clear shadow side on the bottom-right, bright highlight spots.
> Saturated colours with one bright accent colour. Thick dark outline around the whole object.
> No text, no background scenery, no extra objects, no thin details. 512x512.

Older prompts in the tables below still begin "32x32 ... Tibia style": use only their description with the template.

**Frames:** Tibia creatures face 4 directions (south, east, north, west). Each direction has 1 standing frame + 2 walking frames = **12 frames** unless stated. Big creatures are 64×64 (shown as 2×2 tiles).

---

## Batch 1 — Floor 1 and the 4 vocations (Priority: high)

| ✓ | File names | Size / frames | Grok prompt (after the style lock) |
|---|---|---|---|
| [~] | `outfit_vanguard_*` (first draft by the pipeline, in ART_FOR_JAY/vanguard; needs a second pass for more armour detail) | 32×32, 12 | A sturdy armored sword knight in steel plate with a blue tabard and a kite shield, short cape, helmetless with short hair. Walking cycle, 4 directions. |
| [~] | `outfit_ranger_*` (first draft by the pipeline, in ART_FOR_JAY/ranger; needs a second pass) | 32×32, 12 | A nimble ranger in green leather and a hooded cloak, quiver on the back, bracers. Walking cycle, 4 directions. |
| [~] | `outfit_arcanist_*` (first draft by the pipeline, in ART_FOR_JAY/arcanist; needs a second pass) | 32×32, 12 | A battle mage in deep red robes with gold trim and a high collar, glowing runes on the sleeves. Walking cycle, 4 directions. |
| [~] | `outfit_mystic_*` (first draft by the pipeline, in ART_FOR_JAY/mystic; needs a second pass) | 32×32, 12 | A nature mystic in pale green and white robes, leaf-shaped shoulder pieces, wooden beads. Walking cycle, 4 directions. |
| [x] | `mon_field_rat_*` (made by the pipeline, approved by Jay 2026-11-14) | 32×32, 12 | A plump brown field rat with a pink tail, harmless-looking. |
| [~] | `mon_hopper_toad_*` (drafted by the pipeline, in ART_FOR_JAY/toad, waiting for Jay's OK) | 32×32, 12 | A fat green-and-yellow toad with big eyes, mid-hop pose for walking frames. |
| [~] | `mon_sproutling_*` (drafted by the pipeline, in ART_FOR_JAY/sproutling, waiting for Jay's OK) | 32×32, 12 | A small walking plant creature, a bulb body with two leaf arms and a sprout on its head. |
| [~] | `mon_bristle_boar_*` (drafted by the pipeline, in ART_FOR_JAY/boar, waiting for Jay's OK) | 32×32, 12 | A wild boar with dark bristly fur, short tusks, angry red eyes. |
| [~] | `mon_meadow_wolf_*` (drafted by the pipeline, in ART_FOR_JAY/wolf, needs another pass: narrow from the front, no pale belly yet) | 32×32, 12 | A lean grey-brown wolf with a pale belly. |
| [~] | `mon_grey_alpha_*` (drafted by the pipeline, in ART_FOR_JAY/alpha, waiting for Jay's OK) | 32×32, 12 | A bigger silver-grey wolf with a scarred face and a darker mane (elite version of the wolf). |
| [~] | `mon_field_shardling_*` (drafted by the pipeline, in ART_FOR_JAY/shardling, waiting for Jay's OK) | 32×32, 12 | A small creature made of floating pale-blue crystal shards around a glowing core. |
| [~] | `mon_road_bandit_*` (drafted by the pipeline, in ART_FOR_JAY/bandit, waiting for Jay's OK) | 32×32, 12 | A human bandit with a brown hood, a face scarf and a short sword. |
| [~] | `mon_bandit_captain_*` (drafted by the pipeline, in ART_FOR_JAY/captain, waiting for Jay's OK) | 32×32, 12 | A bandit leader with a red sash, a feathered hat and a curved sabre. |
| [~] | `mon_thornsnap_*` (drafted by the pipeline, in ART_FOR_JAY/thornsnap, waiting for Jay's OK) | 32×32, 12 | A snapping plant with a thorny jaw-like flower head on a crawling vine body. |
| [~] | `mon_ruin_sentinel_*` (drafted by the pipeline, in ART_FOR_JAY/sentinel, waiting for Jay's OK) | 32×32, 12 | An old animated stone guard statue, cracked and mossy, holding a stone spear. |
| [~] | `mon_ruin_archer_*` (drafted by the pipeline, in ART_FOR_JAY/archer, waiting for Jay's OK) | 32×32, 12 | A skeletal archer in rotted leather with a bow. |
| [~] | `mon_stonehorn_ram_*` (drafted by the pipeline, in ART_FOR_JAY/ram, waiting for Jay's OK) | 32×32, 12 | A mountain ram with huge curled stone-grey horns and thick wool. |
| [x] | `boss_gate_hound_*` (made by the pipeline, approved by Jay 2026-11-25: "The bosses themselves look great") | **64×64**, 12 | A huge three-headed hound with black fur and ember-orange eyes, spiked collar on each neck. |
| [x] | `boss_axe_lord_*` (made by the pipeline, approved by Jay 2026-11-25: "The bosses themselves look great") | **64×64**, 12 | A towering armored warlord in rusted bronze plate with a horned helm and a giant double-bladed axe. |
| [x] | `boss_axe_lord_blade_*` (second draft 2026-11-25, `art/output/axe_lord_blade`: Jay couldn't see the phase change, so now scorched black plate with fire in the cracks, red eyes, a red-hot edge, torn pauldron and short tabard; approved by Jay 2026-11-25: "Yep much better") | **64×64**, 12 | The same warlord (rusted bronze plate, horned helm) now holding a long curved blade instead of the axe, battle-damaged armor. |
| [ ] | `npc_registrar.png` (registrar drafted by the pipeline, in ART_FOR_JAY/registrar, waiting for Jay's OK), `npc_priest.png` (priest drafted by the pipeline, in ART_FOR_JAY/priest, waiting for Jay's OK), `npc_vesper.png` (Vesper: made by the Blender pipeline, `art/output/vesper/`, approved by Jay 2026-11-14: "it looks flawless to me"), `npc_banker.png` (banker drafted by the pipeline, in ART_FOR_JAY/banker, waiting for Jay's OK), `npc_merchant.png` (merchant drafted by the pipeline, in ART_FOR_JAY/merchant, waiting for Jay's OK) | 32×32, 1 frame each (facing south) | Town NPCs: a clerk with a ledger; a temple priest in white; a sly information broker in a dark purple coat with a feathered hat and a small notebook; a banker with spectacles; a merchant with an apron. |

## Batch 1b — added overnight 2026-11-08 (Priority: medium)

| ✓ | File names | Size / frames | Grok prompt (after the style lock) |
|---|---|---|---|
| [ ] | `mon_old_tusk_*` | 32×32, 12 | A huge old wild boar with one broken tusk, grey-streaked bristles and scars, angry and battle-worn (secret mini-boss). |
| [ ] | `npc_bounty_warden.png` (drafted by the pipeline, in ART_FOR_JAY/warden, waiting for Jay's OK), `npc_guildwarden.png` (drafted by the pipeline, in ART_FOR_JAY/guildwarden, waiting for Jay's OK), `npc_quartermaster.png` (drafted by the pipeline, in ART_FOR_JAY/quartermaster, waiting for Jay's OK) | 32×32, 1 frame each (facing south) | Town NPCs: a stern bounty warden in a dark red coat with a wanted-poster scroll; a guild official in blue robes holding a banner staff; a quartermaster in a leather apron with a crate of arrows and potions. |
| [ ] | `mon_mire_toad_*`, `mon_black_crawler_*` | 32×32, 12 each | A bloated dark-green swamp toad dripping slime; a black, many-legged cave crawler with a shiny carapace (Underkeep monsters). |
| [ ] | `summon_ember_sprite_*`, `summon_wolf_companion_*` | 32×32, 12 each | A small floating fire spirit with a bright core; a loyal grey wolf with a green leaf collar (friendly spell summons). |

## Batch 2 — UI (Priority: high, small)

| ✓ | File names | Size / frames | Grok prompt |
|---|---|---|---|
| [ ] | `ui_cursor_green.png`, `ui_cursor_orange.png`, `ui_cursor_red.png`, `ui_cursor_black.png` | **11×11**, 1 each (the client's skull size) | A small downward-pointing diamond cursor marker floating above a character, glossy, colored green / orange / red / dark red with black outline. |
| [ ] | `ui_floor_badge.png` | 96×32, 1 | A sleek fantasy UI banner plate for showing "Floor 1" text, dark metal with a thin glowing cyan edge, empty center. |
| [ ] | `ui_skill_frame.png`, `ui_skill_frame_ready.png` | 36×36, 1 each | A square skill-slot frame, dark metal; the "ready" version has a soft cyan glow. |
| [ ] | `ui_difficulty_hardcore.png`, `ui_difficulty_deathgame.png` | 12×12, 1 each | A tiny flame icon; a tiny skull-with-crossed-blade icon. |

## Batch 3 — Sword skill icons (on hold: sword skills were shelved on 2026-12-11, `legacy/sword_skills/`)
24 icons at 32×32, 1 frame each, file names `skill_<name>.png`: arc_slash, riposte_line, fourfold_rend, split_earth, hewing_turn, executioners_drop, bell_ringer, crushing_arc, tremor_blow, quickdraw, pinning_shot, arrow_storm, bolt_lance, ratchet_shot, siege_bolt, skewer, javelin_arc, comet_spear, spark_edge, flame_script, starfall_rite, thorn_edge, frost_script, verdant_burst.
Prompt: *"A square fantasy skill icon showing <one-line description of the move>, bold readable silhouette, glowing effect, dark background."* (Claude will add per-icon descriptions when task 1.14 is built.)

## Batch 5 — Spell effects (Priority: medium, added 2026-11-13)
**2026-11-17: made by Claude with the Blender pipeline (art/effects, 18 effects, in the game); ticked rows are done. Only the light arrow is still open.** Every spell already uses the best existing effect, so none of these block anything. Effects are 32×32 per tile, transparent background; "frames" play once, left to right. Design and placeholders: docs/design/spells.md section 6.

| ✓ | File names | Size / frames | Grok prompt (after the style lock) |
|---|---|---|---|
| [x] | `fx_whirlwind_{0..5}.png` | 96×96, 6 | A spinning steel sword arc circling a 3×3 area seen from above, crimson edge glow, motion blur, ring shape with an empty centre. |
| [x] | `fx_skyrend_{0..6}.png` | 32×64, 7 | A tall golden-crimson sword slash coming down onto one tile, bright flash at the bottom on the last frames. |
| [x] | `fx_undying_oath_{0..7}.png` | 32×32, 8 (loop) | A thin golden halo and shield ring circling a character's feet, small sparkles rising. |
| [ ] | `ani_dawn_arrow_{n,ne,e,se,s,sw,w,nw}.png` | 32×32, 1 per direction | A white-gold arrow made of light with a short glowing trail (distance/projectile sprite). |
| [x] | `fx_lightrain_{0..5}.png` | 32×32, 6 | Thin needles of white-gold light falling onto a tile and splashing into small sparks. |
| [x] | `fx_stormcall_{0..5}.png` | 32×64, 6 | A violet lightning bolt striking down onto a tile from a small dark cloud, purple sparks on impact. |
| [x] | `fx_arc_cataclysm_{h,v}_{0..3}.png` | 32×32, 4 per direction | A thick violet lightning beam segment, crackling edges; one horizontal and one vertical version that tile seamlessly. |
| [x] | `fx_thornfield_{0..5}.png` | 32×32, 6 | Green thorny vines bursting up out of the ground and pulling back, a few leaves flying. |
| [x] | `fx_lifeward_{0..7}.png` | 32×32, 8 (loop) | A translucent leaf-green bubble around a character, faint leaf pattern shimmering across it. |

## Batch 4 — Azhrakkar, the Cerulean Ruin (Priority: later, phase 5, but worth starting early)
| ✓ | File names | Size / frames | Grok prompt |
|---|---|---|---|
| [~] | `boss_azhrakkar_*` (walk: first draft by the pipeline, in ART_FOR_JAY/azhrakkar; attack swing not made yet) | **64×64**, 12 | A giant muscular blue-skinned horned fiend with glowing pale-cyan eyes, dark ridged armor plates on the shoulders, wielding an enormous jagged greatsword taller than itself. Menacing, original design. |
| [ ] | `boss_azhrakkar_attack_{s,e,n,w}_{0,1,2}.png` | **64×64**, 12 | The same blue fiend mid-swing with the enormous greatsword, blue fire trailing the blade. |
| [ ] | `fx_cerulean_sweep_{0..5}.png` | 32×32, 6 | A wide blue-fire sword-sweep slash effect, 6-frame animation, transparent background. |

## Shop placeholders (added 2026-11-10)
The donation shop (closed until launch) uses placeholder looks for 2 outfits (Hearth Cloak, Tower Mantle) and 1 mount (Stone Hound). Grok prompts when we get to launch art: "32x32 pixel-art outfit, Tibia style, 4 directions, 3 walk frames, [description]". No sprites needed for testing.

## Batch 1b — Floor 1 redesign (2026-11-11): new monsters and NPCs (Priority: medium)

| ✓ | File names | Size / frames | Grok prompt (after the style lock) |
|---|---|---|---|
| [~] | `mon_meadow_wasp_*` (drafted by the pipeline, in ART_FOR_JAY/wasp, waiting for Jay's OK) | 32×32, 12 | A large striped wasp the size of a dog, yellow and black, translucent wings, a long stinger. |
| [~] | `mon_burrow_mole_*` (drafted by the pipeline, in ART_FOR_JAY/mole, waiting for Jay's OK) | 32×32, 12 | A stocky grey-brown mole with huge pale digging claws, tiny eyes, a pink nose, a little dirt on its back. |
| [~] | `mon_reed_snapper_*` (drafted by the pipeline, in ART_FOR_JAY/snapper, waiting for Jay's OK) | 32×32, 12 | A big green-brown snapping turtle-crab with a reed-covered shell and a hooked beak, standing in shallow water. |
| [~] | `npc_ascendant_veyra_*` (drafted by the pipeline, in ART_FOR_JAY/veyra, waiting for Jay's OK) | 32×32, 12 | A calm priestess-scholar in white and violet robes with a tall collar and a glowing hand, serene face. |
| [~] | `npc_hunter_brannoch_*` (drafted by the pipeline, in ART_FOR_JAY/brannoch, waiting for Jay's OK) | 32×32, 12 | A weathered hunter in brown leathers with a wolf-pelt mantle, a bow across his back, a scar over one eye. |
| [~] | `npc_innkeeper_bess_*` (drafted by the pipeline, in ART_FOR_JAY/bess, waiting for Jay's OK) | 32×32, 12 | A cheerful round innkeeper in an apron with rolled sleeves, a ladle in one hand, red cheeks. |
| [~] | `npc_fisher_corwin_*` (drafted by the pipeline, in ART_FOR_JAY/corwin, waiting for Jay's OK) | 32×32, 12 | A lean fisher in a patched oilskin coat and a floppy hat, a fishing rod over his shoulder. |
| [~] | `npc_guide_pell_*` (drafted by the pipeline, in ART_FOR_JAY/pell, waiting for Jay's OK) | 32×32, 12 | A friendly young guide in a bright tabard with a satchel and a small pennant on a stick, wide smile. |

## First Fall Trophies (Q191, 2026-12-23; Priority: medium, a placeholder works)
- **Drawn and installed 2026-12-23 (items 9212 and 9213; Floor 3's will take 9214).** **One First Fall Trophy per floor boss** (Floor 1: the Axe-Lord of the Stair; Floor 2: the Crowned Aurochs; later floors as they come): a house keepsake for everyone credited with the boss's first fall. Today every one borrows Tibia's golden trophy of excellence (item 9212); the engraving says which boss. Ours must not look like any Tibia trophy (`art/ITEM_RULES.md`), and must read apart from the bosses' own trophy drops (Vane's Broken Haft, the Gate Hound Pelt). Item icon, drawn by Claude; it stands on a house floor.

## PL6 sorting (2026-12-23): which item requests are ours to draw and which keep Tibia's item (Q85)

Every item-icon line in this file was counted: 107 items, and the three Highland Shards that had no row (now in Batch 6) make 110 (the roadmap's "109" was an estimate). The lines below stay as written; this is where each stands.

- **Drawn by Claude, waiting for Jay's look, not installed (57;** code `art/sketches/pl6_finish.py`, install list `art/items/install.json`**):** Batch 6's three Hearth Shards and the three Highland Shards; Batch 9's Beacon Ember; Batch 12's ten waycrystals; Batch 15's eight keepsakes; the First Climb's Agna's wreath and Tam's pendant; the lieutenant badge; Batch FU's four; Batch RW's five boss rewards and seven keepsakes (stew pot, wasp comb, mole-claw rivet, lucky float, stuffed mole, grey pelt, sluice seal); Batch HL7's ten materials and the golden scale; the roll-call wisp; the Spire token.
- **Ordinary things that keep Tibia's own item, no art (41):** Mastery Respec Scroll 28650; Chronicle Cup 5805; tattered map 5706; vault key 9172; stone rubbing 2819, 2833, 4831; Smuggler's Lantern 10289; Captain's Sea Chest 8773; record page 2815; watch log 2821; unsent letter 2818; archive seal 2834; Oathbound Pack 2869 (a blue backpack, was the jewelled one); truffle 3728; turtle egg 5678; the thirteen Floor 1 dishes (Tibia foods 13992, 22187, 14085, 12310, 3724, 10453, 10219, 31560, 3583, 3602, 17820, 6393, 16103); monument rubbing 2815; Agna's flour scoop 3468; Teodric's whistle 12602 (a small whistle, was a pick); pay chest lock 29992 (an old lock, was a piece of iron); Rearguard's inkwell 3509 (an inkwell, was a vase); grazer horn 12312 (stays: the plain horn 19359 is the aurochs crown-horn's until that icon installs); ridge cat pelt 10293; herd bull hide 10307; bellwether fleece 10319; Bellwether's bell 21204; Sallow's coil 3003; First Climb bell 15832; halter 12307; oat cake 11685.
- **Drawn earlier with the Blender pipeline, waiting for the lead's look (11, Batch 14 of 2026-11-27):** the lead's first question for three of them is whether they are ordinary things (inn tankard, plains map, message bottle).
- **In the game (2026-12-23, Jay: "approve pl6-item-icons-55", "approve pl6-nine-more-icons"):** the 57 above and seven of Batch 14 (the four rare Floor 1 weapons, Millrace Boots, Shrinekeeper's Pendant, Warden's Signet); the item each stands on is in `art/items/install.json`.
- **Floor 2, in the game (2026-12-23, Jay: "approve pl6-floor2-gear-17") (17):** the ten class weapons (Highland Edge, Hornbreaker Axe, Mesa Warhammer, Ridgecat Longbow, Strider Arbalest, Mesa Recurve, Wand of Dust Storms, Wand of Mesa Lightning, Highwind Rod, Grazer-Bone Rod), the four class armours (Hornbreaker Plate, Strider Leggings, Mesa-Weave Coat, Grazer-Hide Coat), Bellwether's Bell, the Fallen Colours and the Last Blow Shard (`art/sketches/pl6_finish.py floor2gear`). Each will need a spare item of its own at install: two bows share 3350, two wands 3073, two rods 3067, two coats 3378. Ridge cat pelt, herd bull hide, bellwether fleece and grazer horn keep Tibia's items (ordinary things). Each class piece stands on a spare item that takes the whole entry of the item it stood on before (`tools/gen_gear.py` SPARE_LIKE), so no number changed.
- **Not an icon (1):** the Spire depot chest (Batch SH3) is furniture with more than one view; it stays with the shop's own batch.

## Batch 6 — Gear progression (added 2026-11-23, Priority: medium)
Moving sprites (the mini-bosses) are made by Claude with the Blender pipeline; the still icons below keep a Grok prompt.

| ✓ | File names | Size / frames | Grok prompt / note |
|---|---|---|---|
| [ ] | `mon_hollowfang_*` (pipeline, on `art/models/quadruped.py`) | 32×32, 12 | Hidden mini-boss in Wolf Copse: a huge gaunt wolf, darker and bigger than the Grey Alpha, one torn ear, a ridge of bristling black fur. Compare with Tibia's war wolf. |
| [ ] | `mon_briar_mother_*` (pipeline, crawler rules) | 32×32, 12 | Hidden mini-boss in Thornsnap Hollow: a bloated thornsnap queen, a crown of curled thorns, dark red blooms. Compare with Tibia's carniphila. |
| [ ] | `mon_drowned_warden_*` (pipeline, outfit rules) | 32×32, 12 | Hidden mini-boss under the ruined well: a waterlogged stone knight, moss and weed hanging from rusted plate, green light in the visor. |
| [ ] | `item_hearth_shard_rough.png`, `_cut.png`, `_flawless.png` | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small warm-orange crystal shard; rough = jagged dull chip, cut = clean faceted shard, flawless = glowing gem with a soft halo." |
| [ ] | `item_highland_shard_rough.png`, `_cut.png`, `_flawless.png` (now 16122, 16121, 16127) | 32×32, 1 | Floor 2's upgrade shards (roadmap FB6: custom items that had no row here): the Hearth Shard's three grades in the Highlands' green glass, the same shapes (rough = dull points in a stone crust, cut = a knapped flake, flawless = a whole kite-shaped crystal with a star at its heart). Drawn 2026-12-22 (`art/sketches/pl6_finish.py`), waiting for Jay's look; not installed. |
| [ ] | `item_last_blow_shard.png` (now Tibia's brown crystal splinter, 16123, renamed) | 32×32, 1 | The Last Blow Shard (roadmap FB8): given to whoever strikes the last blow at a floor boss's first fall, bound to them, spent at the Weaponsmith in place of a tier-up's shards. Ours to draw (Q85: a custom item, not a Tibia look-alike): a splinter of the boss's own weapon caught in a shard of gold crystal, a thin crack of light through it, clearly not a Hearth Shard. Claude draws it (PL6 pipeline, `art/items/install.json`). |
| [ ] | `item_mastery_respec_scroll.png` | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a rolled parchment tied with a silver ribbon and a blue wax seal showing a branching tree." |

## Batch 7 (2026-11-24): Floor 1 elites (no art needed yet)
Five rare elites now borrow their ground's monster sprite and glow (a coloured light): Old Bristleback (boar), Moonhowl
(wolf), Mossback Snapper, Blackthorn (thornsnap), Prism Shardling, and (2026-11-25) the Granite Warden on the Old
Quarry's Upper Cut (a grey-gold Ruin Sentinel outfit). Later, each could get a variant of its base creature
from the Blender pipeline (a scarred hide, a mossy shell, a darker thorn crown, a prismatic crystal, a cracked granite
shield) so players spot them at a glance. Not needed for the alpha.
**2026-11-26: all six drafted with the Blender pipeline, waiting for Jay** (`art/output/floor1_elites_preview.png`,
normal monster on the left, elite on the right; all pass the checker):
- `moonhowl`: moon-white wolf, midnight-blue saddle and tail tip, gold crescent on the brow, head held high.
- `bristleback` (Old Bristleback): a dark bark-olive boar with a mantle of long quills tipped bone-white, long curled tusks, amber eyes.
- `mossback` (Mossback Snapper): the snapper's shell buried under bright moss with two orange toadstools, olive skin, red eyes.
- `blackthorn`: an ink-black thornsnap with a blood-dark thorn crown, black barbs and a poison-green throat.
- `prism_shardling`: bigger, six shards in six rainbow colours round a pearl-blue core, plus a ring of white chips.
- `granite_warden`: the Ruin Sentinel in pink-grey granite with gold trim, ochre lichen, amber eyes and a cracked granite tower shield.

**Jay, 2026-11-26:** "love it all. but i think old bristleback should be the common npc and the darker with red top boar
npc should be the elite. upgrade the darker and red boar just a little more if possible. everything else is approved."
So: the quill boar (`bristleback`) is now the common **Bristle Boar**; the charcoal boar with the ember crest becomes
**Old Bristleback**, redrawn a little grander as `old_bristleback` (approved). Moonhowl, Mossback Snapper,
Blackthorn, Prism Shardling and the Granite Warden are approved.
In the game (next restart): the Bristle Boar wears the quill boar (look 119); the elites have looks of their own:
Moonhowl 2330, Old Bristleback 2331 (the upgraded ember-crested boar, approved), Mossback Snapper 2332, Blackthorn 2333,
Prism Shardling 2334, Granite Warden 2335. Preview of the swap: `art/output/boar_swap_preview.png`.

## Batch 7b (2026-11-25): two bandits for the group grounds (Priority: low, placeholders work)
The Smugglers' Cellar and the Old Watchtower now hold mixed packs (DESIGN.md 9.4: a front-liner, a ranged one and a
caster). Two new monsters borrow outfits for now: the **Bandit Crossbowman** (bandit outfit in green and brown, shoots
bolts from range) and the **Hedge Hexer** (a hooded woman in moss colours who casts earth magic and mends hurt allies;
players should learn to kill her first). For the Blender pipeline later (art/OUTFIT_RULES.md, humanoid base): a
crossbow held at the hip, a leather hood with a bolt quiver; the hexer with a bundle of herbs and a crooked staff, a
green glow when she mends.

## Batch 8 (2026-11-24): the Proving (Priority: low, placeholders work)
Made by Claude with the Blender pipeline when the art queue reaches them; until then they borrow stock looks.
- **Bramblejaw** (creature, the Proving's one-person boss): an old, scarred yard boar with brambles tangled in its bristles and a torn ear; bigger and shaggier than the Bristle Boar so it reads as "boss". Closest Tibia look-alike: Boar / War Boar (make ours obviously different: bramble-green and rust colours, the bramble tangle as the signature). Now: Bristle Boar's placeholder look (119).
- **Warden Ketta** (NPC): a stern trainer in a padded gambeson with a staff, keeper of the Proving. Now: a stock outfit (139).

## Batch 9 (2026-11-25): market-research features (Priority: low, placeholders work)
| Done | File | Size, frames | What it is / Grok prompt |
|---|---|---|---|
| [ ] | `item_beacon_ember.png` | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a glowing ember the size of a walnut, orange-red core, small flickering flame on top, soot-dark edges." Now: Tibia's fiery heart. |
| [ ] | `deco_beacon_bowl_unlit.png`, `_lit.png` | 32×32, 1 (lit: 4 frames) | "32x32 pixel-art, Tibia style, transparent background: a waist-high bronze fire bowl on three legs; unlit = cold ash; lit = tall golden flame." Now: Tibia's fire bowl. |
| [ ] | `item_chronicle_cup.png` | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small golden cup engraved with a tower climbing into clouds, a blue ribbon around the stem." Now: Tibia's golden goblet. |
| [ ] | `deco_arena_champion_statue.png` | 32×64, 1 | "Tibia-style pixel-art statue, transparent background, 32x64: a marble warrior on a plinth raising a sword, a laurel at the feet, a blank name plate on the plinth." The Arena MVP's statue in the Hearth Square. Now: Tibia's plain statue (2025). |

## Batch 10 (2026-11-25): login screen (Priority: low, the stock picture works)
| Done | File | Size, frames | What it is / Grok prompt |
|---|---|---|---|
| [ ] | `client/images/background.png` | 1920×1080, 1 | "Fantasy painting, wide 16:9 game login background: a colossal stone spire rising from green plains into the clouds, ten faint rings of light around it (one per floor), a walled town with timber houses at its foot, a stone road and a small band of adventurers (a knight, an archer, a mage, a healer) seen from behind walking toward it, warm morning light, painterly but crisp, no text, keep the bottom fifth calm and darker so a title can sit there." Now: OTClient's stock picture (the title says Spirebound since G5). |

## Batch 12 (2026-11-26): Waycrystals, one per floor (Priority: medium; placeholders work)
Jay's teleport crystals (DESIGN.md 3.7). Ten still icons of the SAME crystal in ten colours, each with its floor number, so a player can tell them apart in a backpack. Until they are drawn the game borrows base-game orbs and crystals (item numbers below; `tools/crystals.py`).

| ✓ | File names | Size / frames | Grok prompt |
|---|---|---|---|
| [ ] | `item_waycrystal_f1.png` (now item 3251) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized warm amber-orange crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 1 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f2.png` (now item 11454) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized leaf green crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 2 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f3.png` (now item 9240) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized bright sky blue crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 3 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f4.png` (now item 5944) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized deep violet crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 4 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f5.png` (now item 8225) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized blood red crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 5 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f6.png` (now item 9102) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized icy cyan crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 6 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f7.png` (now item 9697) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized soft rose pink crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 7 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f8.png` (now item 942) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized pale silver-white crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 8 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f9.png` (now item 9237) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized glossy black with a faint purple glint crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 9 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |
| [ ] | `item_waycrystal_f10.png` (now item 7281) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small hand-sized deep cerulean blue with a sapphire core crystal, a long hexagonal prism with a pointed tip, set in a simple pewter cap with a ring, a tiny engraved number 10 on the cap, a soft glow of the same colour. Same shape for all ten floors, only the colour and the number change." |

## Batch 13 (2026-11-26): small game and the Underkeep mini-boss (Priority: low; placeholders work)
Moving creatures: Claude makes them with the Blender pipeline (`art/`), compared with the closest Tibia creature as the monster art rules say; the notes are design descriptions.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `mon_meadow_hare_*` (pipeline, quadruped) | 32×32, 12 | Small game: a sandy-grey hare with long black-tipped ears and a white tail, always about to bolt. Compare with Tibia's rabbit. |
| [ ] | `mon_dapple_fawn_*` (pipeline, quadruped) | 32×32, 12 | Small game: a slim russet fawn with white dapples along its back and a startled look. Compare with Tibia's deer. |
| [ ] | `mon_thistle_hen_*` (pipeline, crawler rules) | 32×32, 12 | Small game: a speckled brown hen with a purple thistle-tuft crest. Compare with Tibia's chicken. |
| [ ] | `mon_acorn_squirrel_*` (pipeline, quadruped) | 32×32, 12 | Small game: a red squirrel with a huge bushy tail, an acorn in its paws. Compare with Tibia's squirrel. |
| [ ] | `mon_sluice_warden_*` (pipeline, crawler rules) | 64×64, 12 | Underkeep Wing 1 mini-boss: a bloated grey-green sluice toad wearing a rusted iron sluice gate as a collar, water dripping from its jaws. Compare with Tibia's swamp troll / toad: ours is armoured and much bigger. |

## Batch 11 (2026-11-25): money monsters for the website banner (Priority: with each monster)
Jay: the website banner is reserved for "monsters that vets will look forward to running into once in the game. Bosses, the fire boar, and a few others that haven't been made yet." Each walks across the banner as soon as its art is approved (`SHOWCASE` in `tools/gen_site.py`; pictures by `tools/site_art.py`). On the banner now: Azhrakkar, the Bristle Boar and the Grey Alpha.
Shown at true size, never blown up (Jay: "the monsters look a bit bad blown up like that"). A larger website render from the Blender model comes with roadmap N6.

| ✓ | Art name | What | Status |
|---|---|---|---|
| [x] | `azhrakkar` | Floor 10 boss | approved |
| [x] | `alpha` | Grey Alpha, Floor 1 elite | approved |
| [x] | `boar` | The "fire boar" is our red-crested Bristle Boar (Jay: "It might be named frenzied boar or just regular boar with the red on top") | approved |
| [x] | `gate_hound` | Floor 1 field boss (64x64) | approved |
| [x] | `axe_lord`, `axe_lord_blade` | Axe-Lord of the Stair, Floor 1 boss (64x64), both phases | approved |
| [x] | `underkeeper` | The Underkeeper, boss of the Underkeep: a towering skeletal jailer in a cage-helm with a ghost-teal lantern and a dragging chain and padlock | approved 2026-11-26 |
| [~] | `old_tusk` | Old Tusk, Floor 1 secret boss: the Bristle Boar grown ancient (grizzled, one great tusk, old arrows in his back) | drafted 2026-11-25, waiting for Jay |
| [~] | `hollowfang` | Hollowfang, Floor 1 hidden mini-boss: a night-black wolf with a pale mane and one great fang | drafted 2026-11-25, waiting for Jay |
| [~] | `briar_mother` | Briar Mother, Floor 1 hidden mini-boss: a thorny wine-purple mound with three snapping bud heads and a crown of rose petals | drafted 2026-11-25, waiting for Jay |
| [~] | `old_bristleback` | Old Bristleback, Floor 1 elite: the charcoal boar with the ember crest, a little grander (taller crest with glowing coal tips, ember cheek bristles, heavier tusks) | approved 2026-11-26 |
| [x] | `moonhowl` | Moonhowl, Floor 1 elite: a moon-white wolf with a midnight-blue saddle and a gold crescent on its brow, head high as if about to howl | approved 2026-11-26 |
| [x] | `vault_wraith` | Vault Wraith: a violet hooded wraith chained to a floating gold-banded strongbox, coins circling | approved 2026-11-26 |
| [ ] | `twin_fang_warden` | the Twin Fang trial boss (Floor 8) | not made |


Approved 2026-11-26 (Jay: "Approve all"), own looks in tools/make_creature_sheets.py: vanguard_f, ranger_f, arcanist_m, mystic_m (with addons), watchguard, dorrow, smith, alchemist, runewright, bix, crossbowman, hexer, cutthroat, crawler, blightwasp, ridgecat, bull, stonebull, grazer, strider, old_tusk, hollowfang, briar_mother.

## Batch 14 (2026-11-27): adventure layer, rare weapons and secret keepsakes (Priority: medium; placeholders work)
Claude draws these now (`art/ITEM_RULES.md`); the first try was approved in style but the designs looked like Tibia's own items, so the four rare weapons and three keepsakes were redesigned with shapes Tibia doesn't have (Q108, Jay: "Yes, redesign them"; waiting for his look); the tankard, map, bottle and spyglass keep their Tibia items. Rare weapons need a picture of their own so others can tell them from the ordinary weapon (`tools/gen_gear.py`); secret gear and keepsakes are things players show off. Until drawn, the game borrows the base item shown in brackets.

| ✓ | File names | Size / frames | Grok prompt |
|---|---|---|---|
| [ ] | `item_briarguard_sabre.png` (now item 3273) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a curved one-handed sabre with a dark green-bronze blade, a guard of twisted briar thorns wrapped around the grip, a single red berry set in the pommel, a faint red glint along the edge." |
| [ ] | `item_copsewood_bow.png` (now item 9378) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a short hunting bow carved from pale silver birch with dark knots, small living leaves still growing at both tips, a green-dyed string, a faint golden shimmer along the limbs." |
| [ ] | `item_wand_of_ember_script.png` (now item 3075) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a slim charred-black wand carved with glowing orange runes along its length, the tip a curl of ember-red light, tiny sparks drifting off it." |
| [ ] | `item_thornward_rod.png` (now item 3070) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a gnarled dark-wood rod wrapped in a spiral of thorny vine, topped with a closed white rosebud that glows softly pale green." |
| [ ] | `item_millrace_boots.png` (now item 3556) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a pair of soft brown leather boots with a blue-grey waterproof sheen, a small brass millwheel buckle on each, and a wet darker band around the soles as if they just ran through a mill stream." |
| [ ] | `item_shrinekeepers_pendant.png` (now item 3014) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a round weathered-stone pendant on a thin silver chain, a tiny shrine arch carved into it, a soft warm white light glowing from inside the arch." |
| [ ] | `item_wardens_signet.png` (now item 3063) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a heavy dark-iron signet ring with a square face engraved with a key crossed over a barred window, a dull blue stone set in the key's bow." |
| [ ] | `item_inn_tankard.png` (now item 2880) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a dented pewter tankard with a hinged lid, a little stamped hammer-and-anvil mark on its side, foam spilling over the rim." |
| [ ] | `item_brass_spyglass.png` (now item 23512) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a short brass spyglass, three telescoping sections, worn leather wrap in the middle, a glint of sky reflected in the lens." |
| [ ] | `item_plains_map.png` (now item 2823) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a half-unrolled parchment map, hand-drawn green plains with a tiny tower in the middle, ink blots, one corner torn, a red string tying the roll." |
| [ ] | `item_message_bottle.png` (now item 5802) | 32×32, 1 | "32x32 pixel-art item icon, Tibia style, transparent background: a small green glass bottle stoppered with a cork and red wax, a rolled-up note visible inside, a strand of river weed caught around its neck." |

## Batch 15 (2026-11-27): adventure layer Session B, rare roamers and treasure (Priority: medium; placeholders work)
Rare roamers (roadmap AD4) are made by Claude with the Blender pipeline; drafts are in `ART_FOR_JAY/` (start with
`RARE_ROAMERS_for_review.png`, plain grey). Until approved, the game shows a placeholder with a coloured glow. The
Frenzied Boar uses our approved red-crested boar.

| ✓ | Art name | What | Status |
|---|---|---|---|
| [x] | `goldback_toad` | Goldback Toad: a bottle-green, nearly black toad with a gold back studded with nuggets, a tiny gold crown and ruby eyes (Tibia's toad is orange-gold) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `pale_stag` | Pale Stag: an ash-white stag with a charcoal face, throat ruff and legs, great pale antlers with frost-blue tips (Tibia's deer is small and red-brown) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `paymaster` | The Paymaster: the bandits' banker in a black felt hat with a gold band and a green coat, hugging an iron-banded strongbox | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [ ] | `deadeye_sorrel`, `page_thief`, `glasswing`, `ironpurse`, `the_unfinished` | addon-hunt targets and hidden beasts: borrow the crossbowman, hexer, prism shardling, a citizen and the granite warden for now | later |

Still item icons (Grok), 32×32, 1 frame, transparent background. Until drawn, the game borrows the item in brackets.

| ✓ | File name | Grok prompt |
|---|---|---|
| [ ] | `item_tattered_map.png` (now 5706) | "32x32 pixel-art item icon, Tibia style, transparent background: a torn, stained parchment treasure map folded in half, a red X and a dotted path, one corner burnt." |
| [ ] | `item_vault_key.png` (now 9172) | "32x32 pixel-art item icon, Tibia style, transparent background: a heavy black iron key with a round bow shaped like a coin, rust at the teeth." |
| [ ] | `item_stone_rubbing.png` (now 2819, 2833, 4831) | "32x32 pixel-art item icon, Tibia style, transparent background: a small sheet of rough paper with a charcoal rubbing of a carved mason's mark, smudged edges." |
| [ ] | `item_goldbacks_crown.png` (now 5799) | "32x32 pixel-art item icon, Tibia style, transparent background: a tiny three-pointed gold crown with a ruby, sized for a toad, a little dented." |
| [ ] | `item_frenzied_tusk.png` (now 3044) | "32x32 pixel-art item icon, Tibia style, transparent background: a curved ivory boar tusk with a red-black scorch mark at its root, mounted on a small dark wooden plaque." |
| [ ] | `item_pale_antlers.png` (now 12544) | "32x32 pixel-art item icon, Tibia style, transparent background: a pair of white branching stag antlers with frost-blue tips, mounted on a dark wooden shield." |
| [ ] | `item_paymasters_strongbox.png` (now 35571) | "32x32 pixel-art item icon, Tibia style, transparent background: a small dark oak strongbox with brass bands and a brass lock, lid ajar, empty." |
| [ ] | `item_smugglers_lantern.png` (now 10289) | "32x32 pixel-art item icon, Tibia style, transparent background: a shuttered tin signal lantern with a red glass pane, soot on top." |
| [ ] | `item_bandit_banner.png` (now 10415) | "32x32 pixel-art item icon, Tibia style, transparent background: a tattered mud-brown banner on a short pole, a red mask painted on it." |
| [ ] | `item_ruin_idol.png` (now 8146) | "32x32 pixel-art item icon, Tibia style, transparent background: a small weathered grey stone idol of a seated figure with a worn face, lichen in the cracks." |
| [ ] | `item_captains_sea_chest.png` (now 8773) | "32x32 pixel-art item icon, Tibia style, transparent background: a salt-stained blue-grey sea chest with rope handles and iron corners." |
| [ ] | `item_climbers_compass.png` (now 10302) | "32x32 pixel-art item icon, Tibia style, transparent background: an old brass compass whose needle points straight up, a cracked glass face." |
| [ ] | `item_wardwright_tablet.png` (now 28538) | "32x32 pixel-art item icon, Tibia style, transparent background: a small clay tablet covered in neat angular builders' marks, one corner broken off." |

## Batch FD-C (2026-11-27): the First Climb and the Oathroom (Priority: low; placeholders work)
Archivist Maren (an NPC, so she goes through the Blender pipeline, not Grok): an older woman in archive grey with ink-blue
sleeves, spectacles on a cord and a ledger under one arm. Until then she wears a grey citizen outfit.
The Oathkeeper (boss, Blender pipeline): the First Climb's oath-warden, a tall armoured knight in faded blue and bronze
with an unlit lantern on his belt; compare with Tibia's knight-type bosses and make him clearly ours (no helmet crest,
a cracked oath-stone on his chest). Until then a stand-in look is used.

| ✓ | File name | Grok prompt |
|---|---|---|
| [ ] | `item_fc_record_page.png` (now 2815) | "32x32 pixel-art item icon, Tibia style, transparent background: a single yellowed journal page with neat brown handwriting and a torn left edge." |
| [ ] | `item_fc_watch_log.png` (now 2821) | "32x32 pixel-art item icon, Tibia style, transparent background: a thick battered leather log book, its pages swollen, a faded tower stamped on the cover." |
| [ ] | `item_fc_unsent_letter.png` (now 2818) | "32x32 pixel-art item icon, Tibia style, transparent background: a folded letter sealed with dark red wax that was never broken, a soldier's seal of a stair." |
| [ ] | `item_agnas_wreath.png` (now 3605) | "32x32 pixel-art item icon, Tibia style, transparent background: a small round wreath of golden wheat stalks tied with a blue ribbon." |
| [ ] | `item_tams_pendant.png` (now 3039) | "32x32 pixel-art item icon, Tibia style, transparent background: a plain healer's pendant, a smooth green stone on a worn leather cord." |
| [ ] | `item_archive_seal.png` (now 2834) | "32x32 pixel-art item icon, Tibia style, transparent background: a cream certificate with a big ink-blue wax seal showing a quill over a tower." |
| [ ] | `item_oathbound_pack.png` (now 5801) | "32x32 pixel-art item icon, Tibia style, transparent background: a sturdy dark-blue backpack with bronze buckles and a small oath-stone sewn on the flap." |
| [ ] | `object_oath_stone.png` (now stone tile 429) | "32x32 pixel-art floor tile, Tibia style, top-down: a square flagstone with a carved ring and a raised hand in its middle, faint blue in the grooves." |

## Floor 1 depth: ground features, cooking, Town Works (FD2, FD4, FD5; nothing waits on these)
Placeholders work today. Creatures (Blender pipeline): the **Elder Sproutling** (now the sproutling look; a bigger, older
sproutling with a woody trunk and a crown of leaves), the **Nest Queen** (now the wasp look; a long-bodied wasp with a
gold-striped abdomen and torn wings) and the **Bandit Lieutenant** (now the bandit captain look; a red sash and a tin
badge on his chest).

| ✓ | File name | Grok prompt |
|---|---|---|
| [ ] | `object_ratcatcher_bell.png` (now a post 2117) | "32x64 pixel-art object, Tibia style, top-down 3/4 view: a green-bronze hand bell hanging from a short wooden post, rat silhouettes cast into the rim." |
| [ ] | `object_mole_mound.png` (now rock 1787) | "32x32 pixel-art object, Tibia style: a heap of fresh brown earth with a dark round tunnel mouth at its top." |
| [ ] | `object_howling_stone.png` (now stone 4850) | "64x64 pixel-art object, Tibia style: a tall grey standing stone worn into hollows by the wind, faint wolf scratches at its base." |
| [ ] | `object_chime_shard.png` (now crystals 7808-7811) | "32x64 pixel-art object, Tibia style: a tall thin pale crystal shard standing upright, with a soft glow at its tip." |
| [ ] | `object_wanted_poster.png` (now a sign) | "32x32 pixel-art object, Tibia style: a wooden post with a nailed parchment WANTED poster showing a rough bandit sketch." |
| [ ] | `object_signal_brazier.png` (now basin 2113) | "32x32 pixel-art object, Tibia style: a big iron signal brazier on three legs, cold and full of black coals." |
| [ ] | `object_ballista.png` (now 2065) | "64x64 pixel-art object, Tibia style: an old wooden siege ballista on a stone base, a long iron bolt in its groove." |
| [ ] | `object_lily_pad.png` (now 39548 on mud) | "32x32 pixel-art floor tile, Tibia style, top-down: three broad green lily pads with a white night flower on pond water." |
| [ ] | `object_turtle_nest.png` (now 14759) | "32x32 pixel-art object, Tibia style: a shallow scrape in wet sand with four leathery white eggs." |
| [ ] | `item_truffle.png` (now 3728) | "32x32 pixel-art item icon, Tibia style, transparent background: a knobbly black truffle with a little earth on it." |
| [ ] | `item_turtle_egg.png` (now 5678) | "32x32 pixel-art item icon, Tibia style, transparent background: one leathery off-white turtle egg." |
| [ ] | `item_lieutenant_badge.png` (now 9218) | "32x32 pixel-art item icon, Tibia style, transparent background: a dented tin badge shaped like a crossed dagger and key." |
| [ ] | `items_dishes_floor1.png` (13 dishes, now food items) | "A sheet of 13 32x32 pixel-art food icons, Tibia style, transparent background: grilled minnow, smoked perch fillet, seared meat, boar roast, roast truffle, baked turtle egg, carp steak, whiskers fish pie, hunter's roast with truffle, honey-glazed ham, truffle omelette, bramble berry tart, herb-crusted perch." |
| [ ] | `object_works_board.png` (now notice board 2597) | "32x64 pixel-art object, Tibia style: a tall wooden board with a carpenter's plan pinned to it and a coin slot box at its foot." |

## Batch ART-F1 (2026-11-27): Floor 1 creatures that still wore borrowed Tibia looks (art session)
Drawn by Claude with the Blender pipeline; each passes `check_creature.py` and had the DETAIL_RULES pass. Previews (sheet
and 4x walk loops on plain grey) are in `ART_FOR_JAY/<name>/`. Until Jay approves one, the game keeps its placeholder.

| ✓ | Art name | What | Status |
|---|---|---|---|
| [x] | `meadow_hare` | Meadow Hare: a silver-grey hare with a buff wash, very long black-tipped ears with pink insides, a white scut (Tibia's rabbit is plain brown) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `dapple_fawn` | Dapple Fawn: a small dun-taupe fawn on long legs, a dark spine stripe with rows of cream dapples, big dark-rimmed ears (Tibia's deer is a red-brown grown deer) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `thistle_hen` | Thistle Hen: a slate-blue ground hen freckled white, a rust breast, a spiky thistle-purple crest, a cocked bronze-black tail (Tibia's chicken is white with a red comb) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `acorn_squirrel` | Acorn Squirrel: an ash-grey squirrel with a huge dark brush of a tail frosted russet at the end, russet ear tufts and a golden acorn in its mouth (Tibia's is red-brown with a pale tail) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `nest_queen` | Nest Queen: a big queen wasp, a long honey-gold abdomen with burgundy-black bands, an ivory crown of horn spikes, wings torn into ragged strips, an amber venom drop (her wasps are amber and blue-black; Tibia's is lemon) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `elder_sproutling` | Elder Sproutling: the sproutling grown old: a sage bulb face with amber eyes under bark brows and a cracked frown, a bark trunk with moss, twig arms with leaf hands, root feet, a crown of dark leaves with pink blossoms | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `bandit_lieutenant` | Bandit Lieutenant: the road bandit's body with a wine-black hood and cape, a mustard officer's scarf, two long knives, crossed knife belts with throwing knives and a bright tin badge (the captain keeps the red sash; Claude's call, Jay can veto) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `mire_toad` | Mire Toad (Underkeep Wing 1): a big slate-violet cave toad with near-black blotches, glowing poison-green glands behind the eyes and down the flanks, a green spine seam, slime drips (Tibia's toad is orange-gold) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `sluice_warden` | Sluice Warden (Underkeep Wing 1 mini-boss): a giant drowned slate-teal toad with a rusted iron sluice grate grown into its back, a hanging chain, river moss, pale aqua eyes | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `oathkeeper` | The Oathkeeper (Oathroom boss): a tall knight in pale silver plate, a crestless great-helm with a cross visor and warm gold light inside, a faded cornflower tabard and cape, bronze trim, a cracked oath-stone glowing on the chest, a tall shield with an ivory raised hand, a flanged mace, an unlit lantern at the hip (follows Session C's brief) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `bramblejaw` | Bramblejaw (the Proving's boss): an old oxblood-rust yard boar with a shaggy mane, green thorny brambles wound round its body and tangled on its back, a torn ear, a snout scar, small yellowed tusks (Tibia's boar is orange-brown) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `wolf_companion` | Wolf Companion (the Mystic's summon): a pale silver-sage wolf with a dark teal saddle, a garland of green leaves round its neck, jade runes on its shoulders, glowing jade eyes, head and tail up (friendly, never mistaken for a wild wolf) | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [x] | `drain_matron` | The Drain Matron (Underkeep Wing 2 boss): the Mire Toads' bloated mother, plum-bruise skin with ochre mottling, a back honeycombed with pale glowing-green eggs, a swollen yellow throat sac, poison-green eyes; too heavy to hop, she heaves | approved 2026-11-27 ("approved, put them in the game"), in the game |
| [ ] | `moss_crawler`, `mossback_warden`, `sleeping_trunk` | Floor 3 creatures (`maps/floors.py`): not drawn yet, because Floor 1 comes first (Jay, 2026-11-26) | later, when Floor 3 starts |
| [x] | `stairwarden` | The Stairwarden (labyrinth guard, RV5): an empty suit of blackened plate with cold light in the gaps, a slate tabard and a halberd | approved 2026-11-27 ("Approved"), look 2214 |

## Batch 14 (2026-12-02): the Arbiter's own creatures and things (Priority: low; placeholders work)
Made by Claude with the Blender pipeline (`art/`) and sent to Jay to approve, as the art rules say. Until then each uses an existing look.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `warden_mage` (pipeline, humanoid) | 64×64, 12 | The Warden-Mage (roadmap AI2h, the third step of the Arbiter's justice ladder, Q126): a tall robed enforcer in slate and pale gold, a ledger chained to its belt, a staff tipped with a cold blue light; stern, not monstrous. Compare with Tibia's warlock and make it obviously different (no red, no hood, the chained ledger). Meanwhile it wears the Hedge Hexer's look (2209). |
| [ ] | `wisp` (item icon, `art/ITEM_RULES.md`) | 32×32, still or 4 | The roll-call wisp (AI2h): a small floating mote of pale light with a faint ledger-page shape inside, clearly not a gem. Meanwhile a life crystal (3061, fixed in place) lies on the ground. |

## Map pieces (MW7, 2026-12-06)

| Done | Sprite | Size | Notes |
|---|---|---|---|
| [ ] | Millcross water wheel (map object, 2x2, turning) | 64x64, 4 frames | A wooden undershot mill wheel standing in the race on the east wall of the Millcross mill; Claude draws it (art/ITEM_RULES.md), not a Tibia look-alike. |

## Batch FU (2026-12-07): Floor 1 teasers and the Stair Camp (roadmap FU2, FU3; Priority: low, placeholders work)
Item icons by Claude (`art/ITEM_RULES.md`), never a look-alike of a Tibia item; NPCs through the pipeline (`art/OUTFIT_RULES.md`). Until then each uses the placeholder named.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `strange_warm_egg` (item icon) | 32×32, still or 4 | A rare Floor 1 find for Floor 3's kennel: a mottled, faintly glowing egg, warm amber under a cracked slate-blue shell, a hairline crack with light behind it. Not Tibia's hydra or dragon egg. Meanwhile 4839. |
| [ ] | `star_iron` (item icon) | 32×32, still | Floor 6's forge metal, fallen with the shards: a heavy dark lump with silver-white flecks like stars and a glassy blue rim, clearly not ore or a gem. Meanwhile 5888. |
| [ ] | `oversized_bridle` (item icon) | 32×32, still | Tack for Floor 2's Highland beasts: a huge bridle of thick braided leather and brass rings, one ring as wide as a shield boss, too big for a horse. Not Tibia's reins. Meanwhile 12308. |
| [ ] | `sea_chart` (item icon) | 32×32, still | Floor 4's water: a rolled sea-chart, half open, sea-green ink with islands and a compass rose, a smuggler's red seal. Not Tibia's old map or treasure map. Meanwhile 24947. |
| [ ] | `stablemaster_odell`, `kennelwarden_isla`, `harbourmaster_corlo`, `forgemistress_brannagh`, `quartermaster_reyne` (pipeline, humanoid) | 64×64, 12 | The waiting quarter's keepers and the Stair Camp's quartermaster: a weathered stableman with a pitchfork and empty halter; a kennel warden with a whistle and leather apron; a harbour-master in a faded sea coat with a spyglass; a broad forgemistress with soot-black gloves and a cold tongs; a camp quartermaster in practical armour with a ledger board. Meanwhile Tibia outfits. |

## Batch RW (2026-12-07): rewards worth keeping (boss rewards and quest keepsakes; Priority: low, placeholders work)
Item icons by Claude (`art/ITEM_RULES.md`), never a look-alike of a Tibia item. Design: `docs/superpowers/specs/2026-12-07-rewards-worth-keeping-design.md`. Until then each uses the placeholder named (renamed, with its own look text).

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `gate_hound_pelt` (item icon, floor piece) | 32×32, still | The Gate Hound's pelt laid flat as a rug: charcoal-red fur, ember-orange singed edges, the hound's broad head with a burnt-out eye. Not Tibia's fur carpet or bear rug (no brown, the glowing edge). Meanwhile 24427. |
| [ ] | `pass_chain_link` (item icon) | 32×32, still | One huge iron chain link, soot-black, worn bright on the inside where it rubbed, a stamped gate mark on the side. Not a Tibia piece of iron. Meanwhile 3110. |
| [ ] | `vanes_broken_haft` (item icon, wall trophy) | 32×32, still | The snapped haft of the Axe-Lord's axe, dark oak bound in pale brass, the head's socket split; mountable on a wall. Not Tibia's broken sword or axe. Meanwhile 3119. |
| [ ] | `vanes_signet` (item icon) | 32×32, still | A heavy captain's signet ring, dull gold, a stair and star on the bezel, tiny notches round the band. Not a Tibia ring. Meanwhile 3039. |
| [ ] | `rearguard_shield` (item icon, worn) | 32×32, still | Aldric Vane's round shield: weathered steel over oak, a pale-gold stair crest, the rim notched again and again. Not Tibia's dark, dwarven or tower shield. Meanwhile 3421. |
| [ ] | `millcross_stew_pot`, `empty_wasp_comb`, `mole_claw_rivet`, `teodrics_whistle`, `corwins_lucky_float`, `stuffed_burrow_mole`, `alphas_grey_pelt`, `sluice_keepers_seal`, `monument_rubbing`, `agnas_flour_scoop`, `pay_chest_lock`, `rearguards_inkwell` (item icons, house keepsakes) | 32×32 each, still | Quest keepsakes for the house (one per quest; each one's look text says its story): a dented copper stew pot; an empty grey paper wasp comb; a curved claw-shaped rivet; a tin watch whistle on a cord; a red-and-white cork float; a stuffed mole on a plank looking surprised; a grey wolf pelt with a white blaze; a bronze barge seal with a reed mark; a charcoal rubbing on rough paper; a worn wooden flour scoop; a cut padlock; a dry glass inkwell with a quill. None may look like a Tibia item. Meanwhile 2873, 2879, 3110, 3456, 2875, 10294, 7394, 3039, 2815, 3468, 3110, 2876. |

## Batch HL5 (2026-12-07): Highrest's people and the Herd Road (Priority: low; placeholders work)
Built by `tools/highrest_people.py` (people) and `lib/spirebound/highrest.lua` (the story). People through the Blender pipeline (`art/OUTFIT_RULES.md`), as a herders' and climbers' town: wool, hide, horn and slate, never Hearthgate's look. Meanwhile each wears a base Tibia outfit.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `elder_odila` (pipeline, humanoid) | 64×64, 12 | Highrest's elder, about forty but weathered older: a herder's long grey wool coat, a crook taller than she is, a horn tally stick on her belt. Meanwhile 148. |
| [ ] | `innkeeper_morwen`, `woolfactor_petrin`, `shepherdess_nessa`, `ropemaker_iwan`, `winchmaster_bryce`, `herdsman_cadoc`, `stablehand_wyn` (pipeline, humanoid) | 64×64, 12 each | Highrest's working people: an apron over a wool dress (inn); an ink-stained clerk's coat with a fleece tally book (wool factor); a cheese basket and crook (shepherdess); rope coils over both shoulders and tarred hands (ropemaker); a leather harness and huge forearms (winch); a hide cloak and a horn on a cord (herdsman); a stable smock and a broom (stable). Meanwhile 136, 132, 136, 128, 134, 143, 137. |
| [ ] | `banker_hollis`, `quartermaster_tavish`, `trader_gethin`, `outfitter_rhosyn`, `keeper_anwen`, `scout_lowen`, `smith_garrow`, `armourer_brisa`, `runewright_tesk` (pipeline, humanoid) | 64×64, 12 each | Highrest's shops: Highland versions of Hearthgate's trades (slate-grey, wool and hide instead of Hearthgate's colours). Meanwhile 132, 134, 128, 137, 141, 129, 143, 139, 130. |
| [ ] | `climbers_board` (map piece, standing) | 32×32, still | The Tethered Ram's chalk board on a stand: a slate board crowded with chalk names, the oldest line at the top gone white from being chalked over. Meanwhile 2597. |
| [ ] | `sallows_coil`, `first_climb_bell` (item icons) | 32×32 each, still | A coil of old tarred Highland rope with a leather tag; a dented brass bell stamped with an arrow over three strokes. Neither may look like a Tibia item. Meanwhile 3003 and 15832. |

## Batch HL7 (2026-12-07): Floor 2's garrison, named elites, roamers and trade materials (Priority: low; placeholders work)
Built by `tools/floor2_monsters.py`. Creatures through the Blender pipeline (`art/README.md`), compared with the closest Tibia creature (`LOOKALIKES`) and made obviously different; item icons by Claude (`art/ITEM_RULES.md`), never a look-alike of a Tibia item. The Horn Brute, the Crowned Aurochs and the Mesa Wyrmling are already in roadmap HL9.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `hornguard` (pipeline, humanoid) | 64×64, 12 | The Aurochs' labyrinth guard: a herder sworn to the floor boss, horned bronze helm, round hide-covered shield, a short heavy spear, brown and bone colours. Meanwhile Tibia's knight outfit in browns. |
| [ ] | `hornguard_slinger` (pipeline, humanoid) | 64×64, 12 | The guard's ranged partner: hooded, a sling and a pouch of stones, the same bone-and-brown colours, lighter armour. Meanwhile Tibia's hunter outfit in browns. |
| [ ] | `greymane` (pipeline, quadruped) | 64×64, 12 | An old Ridge Cat gone grey at the muzzle and mane, scarred flank, bigger than the Ridge Cat. Meanwhile the Ridge Cat's own look with a glow. |
| [ ] | `hive_regent` (pipeline, crawler) | 64×64, 12 | The Blighthive's queen: a swollen Blight Wasp with a crown-like crest and a sagging egg sac. Meanwhile the Blight Wasp's look. |
| [ ] | `scarback` (pipeline, humanoid) | 64×64, 12 | The cutthroats' chief: a long scar down his bare back, a belt of knives, a red sash. Meanwhile the Hill Cutthroat's look. |
| [ ] | `old_bellwether` (pipeline, quadruped) | 64×64, 12 | The herd's old leader: a huge shaggy grazer with a cracked bronze bell on a leather collar, one horn broken. Meanwhile the Horned Grazer's look. |
| [ ] | `sunscale` (pipeline, quadruped or winged) | 64×64, 12 | A golden wyrmling off the Roost, wings like beaten gold leaf, a pale belly, smoke at the nostrils. Meanwhile a borrowed human outfit (the Mesa Wyrmling's placeholder). |
| [ ] | `grazer_horn`, `ridge_cat_pelt`, `strider_plume`, `cutthroats_knife_belt`, `blight_stinger`, `herd_bull_hide`, `stonehide_plate`, `wyrmling_scale`, `hornguards_helm_horn`, `slingers_woven_cord`, `brute_horn`, `aurochs_crown_horn`, `bellwether_fleece`, `sunscale_shard` (item icons, trade materials) | 32×32 each, still | Floor 2's trade materials, one per monster: a ridged curling horn; a tawny pelt with grey stripes; a dusty long plume; a leather belt with three knife sheaths; a green-black stinger dripping; a thick brown hide with a brand; a grey stone-like plate of hide; a sand-gold scale; a bronze-capped horn off a helm; a braided cord sling; a huge chipped horn; a gilded horn with a crown band; a hank of matted grey fleece; a shard of gold scale. None may look like a Tibia item. Meanwhile 12312, 10293, 11684, 17846, 9651, 10307, 10452, 9665, 15827, 11448, 10321, 19359, 10319, 11550. |
| [ ] | `bellwethers_bell`, `sunscales_golden_scale` (item icons, house keepsakes) | 32×32 each, still | The two roamers' keepsakes: a cracked bronze bell on a strap; a single large scale, gold all the way through. Meanwhile 21204 and 5920. |

## Batch HL12 (2026-12-07): Floor 2's herds, the small game of the open land (Priority: low; placeholders work)
Built with the Blender pipeline (`art/README.md`), checked with `check_creature.py`, compared with the closest Tibia creature (`LOOKALIKES` in `tools/art_refs.py`) and made obviously our own. Shy grazers: the walk must read as a light, quick animal that could bolt any moment.

| Done | Name | Size / frames | Description |
|---|---|---|---|
| [ ] | `highland_roe` (pipeline, quadruped) | 64×64, 12 | A small highland deer, grey-brown with a pale rump and a white flag of a tail, short spiked antlers on the bucks, long ears turned back. Herds of four on the Downs. Meanwhile the Dapple Fawn's look (2343). |
| [ ] | `fell_wether` (pipeline, quadruped) | 64×64, 12 | The herders' half-wild woolly wether: a heavy dun fleece matted with burrs, a black face and legs, two short curled horns, a herder's red raddle mark on its flank. Flocks of five on the Shelf. Meanwhile the Stonehorn Ram's look (607). |
| [ ] | `heath_grouse` (pipeline, small bird) | 32×32, 8 | A plump moorland grouse, mottled red-brown with a red comb over the eye and feathered white feet; it runs low through the grass and bursts up when startled. Coveys of three. Meanwhile the Thistle Hen's look (2344). |

## Batch HL10 (2026-12-08): Floor 2's mounts (Priority: medium; placeholders work, Tibia mount pictures on Jay's PC)
Design: `docs/superpowers/specs/2026-12-07-floor2-mounts-design.md` section 8. Mounts are built with the Blender pipeline on the four-legged model and compared with the closest Tibia mount for size and walk only; the Fell Pony is in progress (`art/models/fell_pony*.py`). Install a finished look by changing `look` in `tools/gen_mounts.py` (it writes `server/core-overrides/XML/mounts.xml`) and the herd animals' `look` in `tools/floor2_monsters.py`.

> **Retired by Jay, 2026-12-27:** "done fighting with the horse. weve successful made other mounts. scrap our horse, recolor the tibia horse and maybe do a bit of work to it and then we will add our horse skin ideas (christmas lights, armor, etc) to the tibian horse." Our own Fell Pony (its models, the grulla and red dun coats, and the three tack sets `tack_parade`, `tack_war_barding`, `tack_festival`) is no longer worked on; nothing is deleted (`art/models/fell_pony*.py`, `art/studio/fell_pony_c`, `art/output/fell_pony_c`, `art/shop/tack.py`, `art/sketches/hl10_pony_*.py`, `hl19_pony_alive.py`). The Dun Fell Pony keeps look 2359 and its name; its picture is now Tibia's horse in our dun (`art/sketches/hl20_tibia_horse.py`, local-only, Q199), and the skins are drawn on that horse (`art/sketches/hl21_horse_skins.py`).

| Done | Name | Size / frames | Description |
|---|---|---|---|
| [ ] | `fell_pony`, `fell_pony_grulla`, `fell_pony_red` (pipeline, quadruped, mount + herd animal) | mount sheet, 4 directions | The Fell Pony in its three herd coats (dun, grulla, red dun). Mount ids 1, 2, 3; herd animals Dun / Grulla / Red Dun Fell Pony. Meanwhile Tibia's rented horses (421, 437, 438). |
| [ ] | `grazer_yearling`, `hornwater_steer`, `chime_hart`, `crowned_calf` (pipeline, quadruped, mounts) | mount sheet, 4 directions | The other four Floor 2 mounts (design 6). Mount ids 4 to 7. Meanwhile Tibia mount pictures 673, 1673, 685, 1672. |
| [ ] | riding pose for each class look (outfit session) | outfit frames, 4 directions, with addons | A rider sits: legs apart, hands on the reins, the approved head unchanged (design 8). Without it the client draws the walking figure standing on the beast. |
| [ ] | `halter`, `oat_cake` (item icons) | 32×32 each, still | A coiled rope halter with a lead; a round, hard honey-oat cake. None may look like a Tibia item. Meanwhile 12307 and 11685. |

## Batch SH1 (2026-12-08): the Spire Shop's catalogue (Priority: low until launch; the shop is off; placeholders work)
Design: `docs/superpowers/specs/2026-12-08-spire-shop-catalogue-design.md` (approved by Jay). Every entry below is in `server/data-spirebound/lib/spirebound/shop.lua` marked `placeholder = true`; SH5 makes the launch pieces, each starting as three sketches for Jay's pick (art rules). Nothing may look like a Tibia outfit, mount or item. Install: an outfit gets `lookType` (and `lookTypeFemale`), a mount `mountId`, a house piece its own `item`.

| Done | Name | Size / frames | Description |
|---|---|---|---|
| [ ] | `spire_token` (item icon) | 32×32, still | The unopened shop token every look arrives as: a small sealed wafer of pale stone with the Spire's mark in gold and a ribbon seal. Must not look like a Tibia item. Meanwhile Tibia's certificate (6498), renamed "Spire token". |
| [ ] | Outfits: `gilded_duelist`, `ashen_knight`, `starweaver`, `frostpelt_hunter` (launch), `brasswright`, `masquerade`, `lanternbearer`, `spire_regent` | outfit sheet, both sexes, base + addon 1 + addon 2, 4 directions, walk | As in the design's table 3.1 (radiant ones have a moving part: glowing seams, twinkling stars, a swaying train). No look yet: bought and opened onto the account, shown once installed. |
| [ ] | Mounts: `emberstag`, `moonpelt_wolf` (launch), `brass_strider`, `glacier_ram`, `royal_charger` | mount sheet, 4 directions, walk | Design 3.2; the mount bar (premium forum mounts). No look yet. |
| [ ] | Tack for the Fell Pony: `tack_parade`, `tack_war_barding`, `tack_festival` | overlay on the Fell Pony's mount sheet | Parade tack, war barding, festival ribbons. |
| [ ] | Wings `ember`, `glass`, `raven`, `autumn_leaf`; auras `gold_motes`, `snow`, `fireflies`, `rune_ring`; trails `sparks`, `petals`, `frost`, `ink` | client effects (SH4) | Never hide a player, a monster or a ground warning. |
| [ ] | Finishers `glass`, `lightning`, `bloom`; level-ups `pillar`, `banners`, `coins` | magic effects (SH4) | Shown when a sword-skill finisher lands / on a level up. |
| [ ] | Title frames `gilt`, `silver`, `ivy`; chat emblems `lantern`, `sword`, `tower`, `star`; profile themes `dawn`, `dusk`, `parchment` | small icons / website art | Name and identity (design 3.4). |
| [ ] | Fishing: rod looks `glowing`, `carved`; bobbers `lantern`, `star` | item look / effect | Design 3.11. |
| [ ] | Room sets `hearthside`, `scholars_study`, `hunters_lodge` (launch), `regents_hall`, `moon_garden`, `music_room`: every `piece_*` in the catalogue | 32×32 or 64×64 furniture, still (piano, harp and music box play a tune) | Each piece's own look; meanwhile Tibia construction kits carrying the piece's name. |
| [ ] | `mannequin`, `trophy_stand`, `room_style`, `aquarium`, `fish_plaque`, house pets `cat`, `hound`, `owl` | furniture / small creatures | Design 3.5; pets wander the house (SH3). |
| [ ] | Staff outfits for the Cook, Doorkeeper, Bard, Gardener; staff livery | NPC outfits | Design 3.6. |
| [ ] | Gravestones `granite`, `marble`, `gilt`; candle ring; character statue | Memorial wall pieces | Design 3.9 (SH6). |
| [ ] | Guild banner fields, borders and emblems; emblem packs; Siege castle skin | banners, map pieces | Design 3.10 (SH6). |
| [ ] | First Ascent (season 1): climbing leathers outfit, mountain goat mount, wind-streamer trail, summit flag | as above | Design 3.12. |
| [ ] | Supporter rewards: Patron emblem, Patron's Mantle outfit, Patron's Courser mount, the square's plinth | as above | Given, never sold (design 3.13). |

## Batch SH3 (2026-12-08): Spire Shop house staff and the extra depot chest (Priority: low until launch; placeholders work)
House staff are NPCs placed in a player's house (`lib/spirebound/staff.lua` KINDS: `look` is the standard outfit, `alt` the outfit bought for them; the livery recolours both). Built with the pipeline like any NPC outfit; sketch first.

| Done | Name | Size / frames | Description |
|---|---|---|---|
| [ ] | `hired_cook` (+ alternate outfit) | NPC outfit, 4 directions | A cook in a flour-dusted apron and rolled sleeves; the bought outfit: a tall white cap and a red neckerchief. Meanwhile Tibia's citizen outfit (128 / 136). |
| [ ] | `hired_doorkeeper` (+ alternate) | NPC outfit, 4 directions | A neat doorkeeper in a long coat with a guest book under one arm; the bought outfit: a tailcoat with brass buttons. Meanwhile the citizen outfit. |
| [ ] | `hired_bard` (+ alternate) | NPC outfit, 4 directions | A bard with a battered lute and a feathered cap; the bought outfit: a patchwork motley. Meanwhile the citizen outfit. |
| [ ] | `hired_gardener` (+ alternate) | NPC outfit, 4 directions | A gardener with soil on both knees and a trowel at the belt; the bought outfit: a wide straw hat and a green smock. Meanwhile the citizen outfit. |
| [ ] | `spire_depot_chest` (item) | 32×32, still, container | The extra depot chest: an iron-bound chest with the Spire's mark on the lid. Must not look like a Tibia chest. Meanwhile Tibia's chest (2472). |
| [ ] | garden beds in four colours | 32×32 each, still | Flower beds the Gardener colours white, red, blue, yellow. Meanwhile Tibia's roses (3656, 3658, 3659, 3660). |

## Batch WA9 (2026-12-21): ascended weapons (roadmap WA9; Priority: low, nothing can ascend until the real Floor 2 boss)
Item icons by Claude (`art/ITEM_RULES.md`). An ascended weapon keeps its awakened weapon's look today; each needs its own icon (and its own item number, so the swap at ascension can show it). Never a look-alike of a Tibia item.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [x] drawn and installed 2026-12-23 in star-metal (the lead's pick of three; `art/output/*_ascended/`) | `ascended_<weapon>` for each Floor 1 awakened weapon (Stairlord's Edge, Cleaver, Maul, and the other classes' awakened weapons in `lib/spirebound/gear_data.lua`) | 32×32, still | The awakened weapon's own icon, improved on top: a thin pale-gold line carved along the blade or haft (the climber's name, too small to read) and a faint blue glint at the tip, as the sparkle its hits make. Same silhouette, so it is known at a glance. Meanwhile the awakened weapon's look. |

## Batch SP2 (2026-12-21): the class spell clocks (roadmap SP2; Priority: medium, stock effects and icons stand in)
Made by Claude (spell icons: `art/ITEM_RULES.md`; effects: the 18 of ours are due to be redrawn by hand, and these are best drawn with them). Nothing here is drawn yet. The spell list uses the stock icon of the spell's kind meanwhile; each effect names what plays today.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `spell_crescent_cut`, `spell_earthsplitter`, `spell_tremor_stomp`, `spell_lance_shot`, `spell_cinder_burst`, `spell_static_field`, `spell_springtide` | 32×32, still | Icons for the seven new spells, in each class's own colours (Vanguard steel and red, Ranger green and gold, Arcanist ember and violet, Mystic frost and leaf). |
| [ ] | `fx_hew_finish` | 32×32, 6 | Heavy Strike's finishing blow (Hew, level 53): a red flash through the steel arc. Meanwhile the plain red hit. |
| [ ] | `fx_lance_arrow` (missile) | 32×32, 8 directions | Lance Shot's long bright arrow, the Ranger's line through seven squares. Meanwhile the sniper arrow. |
| [ ] | `fx_static_ground` | 32×32, 6, loops | Static Field: crackling violet ground that stays for six seconds. Meanwhile Tibia's energy area. |
| [ ] | `fx_spring_ring` | 64×64, 6 | Springtide: a ring of spring water rising round the Mystic and the party. Meanwhile green rings with our bloom. |
| [ ] | rank 2 and rank 3 looks for the twelve signature spells (Heavy Strike, Whirlwind, Earthsplitter; Piercing Shot, Scatter Shot, Ricochet; Ember Strike, Fireburst Wave, Arc Beam; Frost Strike, Frost Wave, Mend Other) | 24 effects, sizes as their rank 1 effect | A visibly grander version at each rank: the reward a player sees for hundreds of casts. Meanwhile each rank adds a stock effect on top (`evolve` in `lib/spirebound/spells.lua`). |
| [ ] | `spell_locked_frame` | 32×32, still | A frame for the one greyed "next spell" in the spell list (a closed clasp over the icon). Meanwhile the icon is simply dimmed. |

## Batch SH2 (2026-12-22): the Spire Shop window's placeholder pictures (Priority: low until launch; the shop is off)
Until SH5 installs each look, the window's preview and try-on show a Tibia outfit or mount on Jay's PC only, marked "placeholder picture" in the window (`SpireShop.PREVIEW` in `lib/spirebound/shop.lua`): Gilded Duelist 132/140, Ashen Knight 268/269, Starweaver 325/324, Frostpelt Hunter 251/252, Brasswright and the First Ascent leathers 367/366, Masquerade 152/156, Lanternbearer 151/155, Spire Regent 289/288; mounts Emberstag 372, Moonpelt Wolf 390, Brass Strider 369, Glacier Ram and the First Ascent goat 371, Royal Charger 571; the three tack sets on the Dun Fell Pony (2359). Wings, auras, trails, effects, name looks, memorials and guild things show the buyer as they are until their art exists. Replace each when its own art is installed; no new picture is needed for the window itself (its top-bar button uses the client's shop icon).

## Batch AI4 (2026-12-22): hired companions (roadmap AI4; Priority: low, placeholders work)
Made by the art pipeline (`art/OUTFIT_RULES.md`, humanoid), drawn first by a Fable session and shown to Jay through the lead (sketch first). Until then each wears a borrowed Tibia outfit (knight, mage, warrior) in companion colours.

| ✓ | File names | Size / frames | Note |
|---|---|---|---|
| [ ] | `hired_shieldbearer`, `hired_mender`, `hired_striker` (pipeline, humanoid) | 64×64, 12 each | Three plain sellswords of the Company Board, one look per kind so a player tells them apart at a glance: a shieldbearer behind a big round board shield in worn grey-blue; a mender in a long green travelling coat with a satchel of bandages; a striker in a short brown leather jerkin with two light blades. Hired help, not heroes: no gold, no glow. Not Tibia's knight, druid or warrior outfits. Meanwhile looks 131, 130, 134. |

## Batch FB12 (2026-12-23): every Floors 1 and 2 look nobody had asked for (roadmap FB12; Priority: medium, the gate for Floor 3)
Every creature on Floors 1 and 2 that still wears a Tibia look or borrows another creature's look, and had no request of its own. Made the usual way: sketch first, then Fable draws the key frame and Opus does the rest, compared with the closest Tibia look below (`LOOKALIKES` in `tools/art_refs.py`) and kept obviously different. "Signature" is the feature that makes it ours at a glance. The six Floor 1 looks have Jay's pick (sketch A, 2026-12-23); the other signatures are Claude's call until a sketch is picked.

| ✓ | Art name | Wears today | Closest Tibia looks | Signature | Status |
|---|---|---|---|---|---|
| [ ] | `deep_sentinel` | Tibia knight outfit (131) | Stone Golem (67), Gargoyle (95) | Our Floor 1 stone sentinel grown old in the dark: twice the size, pale crystals through its shoulders, one lamp eye, a pillar for a club | Jay picked sketch A (PL4); standing frames in hand (pl4-floor) |
| [ ] | `iron_shade` | Tibia hunter outfit (129) | Ghost (48), Skeleton Warrior (298) | Empty black plate: the helm floats a hand above the collar on violet fire, lightning between the gauntlets | Jay picked sketch A (PL4); in hand |
| [ ] | `keep_warden` | Tibia knight outfit (131) | Skeleton Warrior (298), Knight outfit (131) | A guard who carries the gate: a length of portcullis for a shield, a great key for a mace | Jay picked sketch A (PL4); in hand |
| [ ] | `vault_warden` | Tibia knight outfit (131) | Skeleton Warrior (298), Knight outfit (131) | The door bearer: a giant in black plate whose shield is the vault's round door and whose sword is its key | Jay picked sketch A (PL4); in hand |
| [ ] | `drowned_warden` | Tibia knight outfit (131) | Ghost (48), Knight outfit (131) | Green waterlogged plate hung with weed and barnacles, a ship's anchor over the shoulder | Jay picked sketch A (PL4); in hand |
| [ ] | `patrolman_teodric` | Tibia outfit 134 | Citizen outfit (128), Knight outfit (131) | The survivor: helmet lost, head bandaged, arm in a sling, a broken halberd for a crutch, the watch's red faded and muddy | Jay picked sketch A (PL4); in hand |
| [ ] | `mesa_wyrmling` | Tibia hunter outfit (129), a human | Dragon Hatchling (271) | Long and low, not the upright hatchling: a neck frill and a clubbed tail are its two shapes; sun-baked mesa colours | HL9 has its brief (camera fitted on 271); sketch next |
| [ ] | `crowned_aurochs` | Tibia minotaur (15) | Water Buffalo (523), Mammoth (199), Behemoth (55), Minotaur (25) | The floor boss: a huge wild bull whose horns grow into a crown; only its horn icon was requested before | HL9 (model built, not approved); the whole look is requested here |
| [ ] | `duskfang` | the Moonhowl's look (2330) | War Wolf (3), Winter Wolf (52) | The Dusk wolves' leader: a dusk-blue wolf with a pale howling-moon mark and raised hackles (Pack howl) | Claude's call; sketch first |
| [ ] | `gloamthorn` | Blackthorn's look (2333) | Carniphila (120), Spit Nettle (221) | A dusk thornsnap heavy with dark seed pods that split and drip violet poison (Seed burst) | Claude's call; sketch first |
| [ ] | `old_siltjaw` | the Mossback's look (2332) | Thornback Tortoise (198), Crab (112) | A huge old snapper caked in silt with river reeds trailing from its shell and a hooked jaw (Undertow) | Claude's call; sketch first |
| [ ] | `the_dimming_prism` | the Prism Shardling's look (2334) | Wisp (294), Crystal Spider (263) | A shardling gone dark: smoky crystal whose light pulses inward, one bright facet that throws it back (Refract) | Claude's call; sketch first |
| [ ] | `lanternless_kett` | the bandit captain's look (2202) | Hunter outfit (129), Citizen outfit (128) | The bandit who hunts at dusk: a black-hooded ambusher with a broken, unlit lantern on his belt and two hooked knives (Ambush) | Claude's call; sketch first |
| [ ] | `the_grey_foreman` | the Granite Warden's look (2335) | Stone Golem (67), Behemoth (55) | The quarry's foreman turned to stone: a grey hulk with a stonecutter's maul and a chain of rubble hanging from it (Rockfall) | Claude's call; sketch first |
| [ ] | `the_undermother` | a Tibia look (26) | Mole (1048), Badger (105) | The Dusk moles' mother: a great pale-bellied mole with huge digging claws and a ruff of loose earth (Undermine) | Claude's call; sketch first |
| [ ] | `vigil_captain_ossery` | the Stairwarden's look (2214) | Skeleton Warrior (298), Knight outfit (131) | The garrison's dead captain still on watch: a tall tattered banner on his back and a cracked vigil lamp (Rally) | Claude's call; sketch first |
| [ ] | `pen_rat` | Tibia's look 56 | Rat (21), Cave Rat (56) | The yard's pen rat: a fat straw-flecked rat with a chewed ear and a stolen cheese rind | Claude's call; sketch first (a cousin may stay a cousin if Jay accepts it) |
| [ ] | `vault_rat` | Tibia's look 56 | Rat (21), Cave Rat (56) | The Underkeep's rat: lean and soot-grey with a coin in its teeth and a rusted ring round its tail | Claude's call; sketch first (may stay a cousin) |
| [ ] | `the_page_thief` | the Hedge Hexer's look (2209) | Hunter outfit (129), Citizen outfit (128) | The Ember Gauntlets' quarry: a thin hooded thief with torn spell pages stuffed in his belt and a faint ember glow at the fingertips | Claude's call; sketch first |
| [ ] | `deadeye_sorrel` | the Crossbowman's look (2208) | Hunter outfit (129) | The addon-hunt marksman: a sorrel-red cloak, a long crossbow with a brass sight, one eye patched | Claude's call; sketch first |
- **2026-12-28: Doorwarden Elka** (the room after the Proving, the first person every new player talks to in peace) wears a borrowed townswoman's look; she needs one of her own (Fable).
