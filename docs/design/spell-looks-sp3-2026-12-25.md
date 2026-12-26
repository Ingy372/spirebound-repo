# SP3: every spell a look of its own (2026-12-25)

Jay: "mix it up so every strike isnt the same as the last one" (Vanguard); "a majority of its spells are a gray splatter" (Ranger); "the last spell any class unlocks should be the coolest looking visually".

## What was wrong

- **The grey splat is the engine's own hit mark.** Every damaging hit gets one from the server program (grey for bloodless creatures, red for blood). The game client lays a newer effect *under* an older one, so the mark covered our drawing. Fix: our effects carry the client's "draw on top" flag (`top` in `effects.json`, written by `tools/install_effects.py`). Set in the staged build only; it goes live with the first batch Jay approves.
- **Shared looks among spells still in use, before this work:** Vanguard: the steel slash on 6 (Heavy Strike, Rending Blow, Bloodoath Strike, Sunder, Whirlwind, Crescent Cut) and twice more on style strikes; the block puff on Shield Bash, Iron Hide, Counterguard and most guards; the gold ring on nearly every guard; ground crack on Iron Reach, Charge, Hearthbreaker, Earthsplitter, Tremor Stomp. Ranger: the green hit mark on Piercing Shot, Double Nock, Rapid Volley, Scatter Shot, Ricochet, Lance Shot, Truesight Arrow, Farshot and Arrow Squall.

## The new looks (all staged, none in the game)

Which drawing goes on which spell: `art/effects/looks_sp3.lua`. Drawings: `art/effects/hand/`, numbers 455 and up.

| Spell | Look |
|---|---|
| Heavy Strike, Earthsplitter, Challenge | unchanged |
| Second Wind | tongues of warm light climbing the body |
| Shield Bash | a hard white bang, dents flying off |
| Rending Blow | three ragged red tears that run |
| Hearthbreaker | a great hammer comes down, the ground cracks red |
| Crescent Cut | a flat golden sweep, left to right |
| Rally Cry / Intimidate | a war shout, gold / red |
| Whirlwind | a small dust twister on each tile |
| Iron Reach | a hook bites, its chain hauls tight |
| Charge | clods and dust off running boots |
| Bloodoath Strike | two crossed cuts, the blood drawn up out of them |
| Iron Hide | iron bands clap shut round the body |
| Counterguard | a hedge of blades springs out |
| Sunder | a breastplate splits in two |
| Tremor Stomp | slabs of ground jump and drop |
| Battle Hymn | a great horn sounds |
| Shieldwall Vow / Iron Bastion / Riposte Guard | three tower shields / a castle wall rises / two swords cross |
| Red Reckoning / Crimson Verdict / Thunder Cleave | a red war axe / a huge red half moon, the ground splits / a lightning blade, forks along the ground |
| **Mountainbreaker (300)** | a mountain bursts up, a golden blade splits it, the ground heaves outward |
| Heart of Cinders | a heart of coal beats for two seconds, then a fireball |
| Sundering Bolt | violet glow on the caster; the air tears open black |
| Skybrand | one great rock, fire washing outward |
| Meteor Rain | many small dark rocks on fire tails |
| Eye of the Tempest | warned by crawling charge (a look Jay approved for Static Field) |
| **Elemental Chaos (300)** | fire, ice and spark circle the caster; the ground answers with all three; a three-coloured burst |
| Double Nock / Rapid Volley | two arrows / five arrows hammering in |
| Scatter Shot / Arrow Squall / Pinning Volley | short arrows standing in the tile / slanting arrow rain / one long arrow straight down |
| Recoil Shot | the arrow blows up green |
| Tracker's Mark | four green fangs lock on a red point |
| Ricochet | the shot bends and leaves again |
| Mercy Shot | a black arrow, a red flash, a white feather |
| Lance Shot | splinters of green light along the line |
| Truesight Arrow / Farshot | an eye the arrow pierces / a war arrow clean through |
| Snare / Snare Net / Caltrops | roots / a falling net / caltrops |
| Disengage, Scatterwind | green wind swirl |
| **Constellation (300)** | a bow of stars is drawn and loosed; stars land on every tile |
| **Worldroot (300)** | a tree of light grows, flowers and gives its leaves; flowers spring up round it |

Kept as they are because Jay likes them: the Ranger's light spells. Still to draw: the Vanguard's guards above level 49, which share the gold ring; an icon for Elemental Chaos (it keeps the big fire icon meanwhile).

## Elemental Chaos

In Worldfire's row (number 394): same level, mana, cooldown, area and total. Every hit is three hits, fire, ice and energy, whose parts add up exactly to the old number. Only the fire part can set off or leave an elemental clash, or the spell would clash with itself and gain damage. Two effects of the split: a monster's resistances now count per element, and bonuses to fire apply to a third of it.

## The Mystic after Jay's notes (2026-12-25, drawn by Fable from here on)

Jay: "a session of fable needs to do all artwork. spells included". The 55 looks above were drawn by Opus, are not approved and are never installed; they are ideas at most.

Which Mystic spells share an effect today (from the spell table):

| Effect today | Spells wearing it |
|---|---|
| The one flower (BLOOM) | Mend Other, Bloomburst, Mass Mend, Rejuvenate, Linked Mend, Verdant Renewal, Wildheart, Worldroot, Wellspring, Verdant Surge, Sanctuary Bloom, Second Dawn, Springtide (13) |
| The thorns (THORN_BURST) | Sapdrain, Bramble Patch, Vinewall, Barkskin, Thornfield, Verdant Renewal, Overgrowth, Wildheart, Worldroot, Verdant Surge, Sanctuary Bloom, Bramble Maw, Worldvine Grasp and others (about 15) |
| The ice crystals (ICE_SPIRES) | Rimebind, Glacier Core, Icefall, Winter's Breath, Hoarfrost Prison (Icefall and Hoarfrost Prison also share the frost warning) |
| The leaf bubble (LEAF_WARD) | Mist Veil, Lifeward, Lifeseed, Verdant Lash |

So Jay's three guesses were right: Icefall is the same ice as Glacier Core, Winter's Breath and Hoarfrost Prison; Verdant Renewal is thorns then the flower, the same as Verdant Surge, Wildheart, Worldroot and Sanctuary Bloom; Overgrowth is the same thorns as Thornfield, Bramble Maw and Worldvine Grasp.

First batch for his judgement (`art/effects/hand/layin/fable_mystic.py`, numbers 510 to 519 in the staging pack only, worn through `art/effects/looks_fable.lua` on the filming server only):

| Spell | New look |
|---|---|
| Bloomburst | Three pink blossoms open round the friend and one on each tile beside them, then all burst into petals |
| Rejuvenate | Three leaf-winged moths wind up round the friend, shedding gold dust |
| Winter's Breath | A great ice flake forms over the caster and shatters; curls of snowy wind roll over every tile and leave it frozen |
| Worldroot | A tree three tiles tall grows over the caster (two effects, one on the tile above), roots heave beside it, gold leaves fall on everyone healed |

The tree needed one small script change: a `show` entry may name its tiles (`tiles = { { 0, -1 } }`). The rest of the class waits for his answer.

### Round two (2026-12-25, after Jay's notes on the first four)

Jay: Bloomburst "its still to simple ... give a quick area of green flowers followed by red flowers only around the caster. the red flowers are what burst and do damage"; "worldroot doesnt match the game"; and buffs stay small (`art/CLAUDE.md`). Drawn in `art/effects/hand/layin/fable_mystic2.py`, numbers 520 to 533 in the staging pack only.

| Spell | Round two |
|---|---|
| Bloomburst | `green_bloom` at the healed person's feet; `red_burst_a/b/c` shared out over the eight tiles round them (green shoots, red flowers, burst). The hit lands 400 ms later, on the burst (`burstEffects`, `burstDelay`; the damage is unchanged, and a spell without `burstDelay` behaves as before) |
| Worldroot | `root_clasp` on each person healed, one tile; no cast look, nothing on empty tiles |
| Winter's Breath | One storm drawn 192 x 192 and cut into nine effects (`winter_storm_00` to `_22`) shown on the tiles (-2, 0, 2) x (-2, 0, 2) round the caster; no per-tile look |
| Rejuvenate | The same moths, kept below the name |

## Floor 1 samples (2026-12-25, Fable): the weapon strikes and one spell for each other class

Jay: "knock out all of the remaining artwork for floor 1. remember, samples. once the sample is approved then we will draw all facing and everything else needed." Drawn in `art/effects/hand/layin/fable_f1.py`; staging pack only (effects 534 to 541, missiles 107 to 111 and 113); one approvals item each.

| Sample | Missile (east only finished) | Hit |
|---|---|---|
| Wand of Hearth Sparks | `hearth_sparks` 107 | `hearth_pop` |
| Reedroot Rod | `reed_dart` 108 | `reed_splash` |
| Trailwarden Bow | `warden_arrow` 109 | the ordinary hit |
| Trailwarden Crossbow | `warden_bolt` 110 | `bolt_punch` |
| Trailwarden Spear | `warden_spear` 111 | `spear_dust` |
| Rending Blow (Vanguard) | none | `rending_saw` (no steel arc, no stock blood) |
| Double Nock (Ranger) | `warden_arrow`, once per hit | `twin_thunk`, once |
| Sundering Bolt (Arcanist) | `sunder_bolt` 113 | `sunder_gather` on the caster, `sunder_break` on the target |

The missiles are the size of Tibia's own (his note on the first roughs: "all of this looks like its from a totall different game"). The north-east picture of each is the east one turned by the script, only so the tool has it; every other direction waits for his yes. No weapon is wired: the films use the test command `/pilot strike missile hit [times] [monster]` (a monster stands four tiles east and does not walk; the missile flies to it every two seconds).

## 2026-12-26: what Jay approved is in the game's files; the next samples are drawn

**Approved and installed (effects 455 to 475, missiles 107, 109, 110, 111, 113; they draw over the engine's hit mark, `TOP_FROM` in `art/effects/paints.py`):** the wand, bow, crossbow and spear strikes (wired by `server/data-spirebound/scripts/spirebound/weapon_strikes.lua`: looks only, the engine still works out every hit; special arrows and bolts keep their own; a plain shot that misses wears the look of the last plain shot that hit), Double Nock, Sundering Bolt, and the Mystic's Bloomburst, Rejuvenate, Winter's Breath and Worldroot. Each strike has a hand-drawn diagonal now, not a turned copy. Double Nock's white puff is the engine's own mark on a bloodless monster (the filming Shardling), not ours. Sundering Bolt's "second bolt" in the film was the monster's own shot coming back.

**Sent back:** the rod's shot ("the reed is almost seen as an arrow. it needs to be something else"): now `moss_clod`, a round clod of wet moss and root (staging missile 108).

**Next samples, drawn and staged, not filmed yet (the PC is busy with a tester run):** `art/effects/hand/layin/fable_ra.py` and `fable_m3.py`.

| Spell | Look |
|---|---|
| Recoil Shot (Ranger 11) | `recoil_blast`: a hard white knock, tongues of driven air thrown outward |
| Snare (Ranger 14) | `snare_noose`: a rope noose jerks shut round the legs on a line to a stake |
| Scatter Shot (Ranger 16) | `scatter_stick_a/b`: short arrows stand in the ground on each tile and shiver |
| Tracker's Mark (Ranger 22) | `mark_ribbon`: a marking arrow with a long red ribbon beside the quarry |
| Heart of Cinders (Arcanist) | `cinder_heart` beats over the target for the two seconds, then `cinder_burst` |
| Eye of the Tempest (Arcanist) | `tempest_eye_00..11`: a wheeling wall of cloud with an eye, over the area before the lightning |
| Sapdrain (Mystic 11) | `sap_draw`: amber sap wells out in beads and is drawn up and away |
| Springtide (Mystic 17, a buff) | `spring_lap`: spring water wells round the feet, a ripple, three drops |
| Bramble Patch (Mystic 25) | `briar_a`: a low briar cane arches over each tile, hooked thorns, red hips |
| Barkskin (Mystic 32, a buff) | `bark_plates`: plates of bark clap on at the sides from the ground up, then flake away |

The Ranger's and Mystic's style spells listed at level 1 come after the spells every player of the class gets.
