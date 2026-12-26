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
