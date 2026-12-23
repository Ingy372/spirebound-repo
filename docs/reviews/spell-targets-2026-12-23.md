# Spell targets read by tiles (2026-12-23)

**What changed.** Every spell, heal and aura that looked for its targets with the engine's "who is near" list
(`Game.getSpectators`) now reads the tiles themselves through one shared function, `SpireSpells.around` in
`lib/spirebound/spells.lua` (radius across, radius up and down, players only if asked). That is 10 places in the spells
(Rally Cry and the banner, Intimidate's slow, Keen Sight, Sanctified Ground and Wellspring, the summons' taunt, the
weakness spread, chain jumps, the pull, the form pulses and the mark jump), the Pathfinder reveal aura, and the
companions' boss check, taunt and neighbour check. Damage numbers are untouched.

The direct-damage area spells (Whirlwind, Stormcall, Thornfield and the rest) never used that list: the engine's own
combat areas hit every tile of the shape, so they were already right.

**Played** on the test copy, real characters, one class each, ten casts per spell at a Bristle Boar made a moment
before (one tile away, inside every shape) with a second boar four tiles away (outside them all), both made the way
the Rally Cry test made them:

| Class | Spell | Before (ten casts) | After |
|---|---|---|---|
| Vanguard | Whirlwind | 10 hit, far boar 0 | 10, 0 |
| Vanguard | Intimidate (slow, radius 2: uses the finder) | 10, 0 | 10, 0 |
| Ranger | Scatterwind | 10, 0 | 10, 0 |
| Ranger | Sanctified Ground (heal, uses the finder) | healed 10 of 10 | 10 of 10 |
| Arcanist | Repulse | 10, 0 | 10, 0 |
| Arcanist | Stormcall | 10, 0 | 9 then 10 (rerun), 0: its bolts fall at random, and it never used the list |
| Mystic | Thornfield | 10, 0 | 10, 0 |

So no class's area spell missed a just-made monster in ten casts, before or after, and none reached outside its
radius. The list's misses that started this (Rally Cry's first cast turned nothing about 4 in 10 times, and the list
named creatures 8 tiles out for radius 3) did not show for these spells. The move takes the same risk away from all of
them. Wellspring is a Lost Art (found, not learned by level), so the test character could not cast it.
