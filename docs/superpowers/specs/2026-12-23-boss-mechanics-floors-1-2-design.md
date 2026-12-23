# Boss mechanics for Floors 1 and 2: what they do today and what to add (design note, for the lead's yes)

Status: **a proposal, nothing built.** Written 2026-12-23 from Jay's answer on the Axe-Lord: "6 players at 5 minutes is
probably ok. there should be boss mechanics that are happening. things to dodge, times to move in closer to the boss,
times to move away, and other fun boss mechanics." No health or damage raise. Claude's calls throughout (Jay can veto).

## The rules every mechanic follows

- **One warning language.** An **orange circle (effect 417)** on a tile means "this tile is about to be hit: leave it".
  A **teal circle (effect 418)** means "the safe place: stand here". Both are drawn on every affected tile when the
  warning starts and again each second until it lands, so a player who looks away a moment still sees it. The boss
  also yells one short line naming what is coming (in Portuguese and Spanish too). Today's marks use red smoke for 0.6
  to 1 second; the new mechanics use the circles and the longer warnings below, and the old red-smoke marks move to them.
- **Time to react at Tibia walking speed.** A level-30 character (base speed 170 plus 2 a level: about 228) takes
  about 0.65 s a tile on plain floor. The warning is **2.0 s when one or two steps are enough, 3.0 s when it means
  three or four tiles** (half a second to see it, the rest to walk), never under 1.8 s.
- **The same difficulty for a party that plays it right.** A dodged mechanic costs nothing, so each one replaces
  damage the boss does today: while a big mechanic is being warned and lands, **the boss does not melee or cast its
  ordinary attacks** (he is winding up), and the random marks he throws today come less often or go. A party that
  plays it right takes about the same damage over the fight as today and kills in about the same time (the Axe-Lord: six
  players, about 5 minutes). A party that ignores it takes the numbers given under each.
- **Health for comparison** (185 at level 8, then 5, 10 or 15 a level): at level 30 a caster has about 295, a Ranger
  405, a Vanguard 515; at level 50 about 395, 605 and 815 (more with gear; casters behind their mana shield lose mana
  instead).
- **Built once, used by all:** `SpireBoss.telegraph(boss, {danger = tiles, safe = tiles}, ms, onLand)` in
  `lib/spirebound/bosses.lua` (the circles, the repeat each second, the yell, the boss's pause, the hit on the danger
  tiles or on everyone not on a safe tile). `markTiles` keeps working and is switched to it.

## How the testers learn them (one rule for all, two special cases)

The autopilot already steps off the Sluice Warden's flood marks, which the server sends to Pilot characters as pilot
marks. The new helper sends every warning the same way, with its kind: **danger** tiles or **safe** tiles. Two tester
rules then cover every mechanic below:
1. **On danger tiles:** walk to the nearest walkable tile that is not marked, and wait there until the warning lands.
2. **On safe tiles:** walk to the nearest safe tile and stay until it lands (a caster gives up range to do so).
Special cases: **hide behind a pillar** (the Gate Hound's howl, already taught as `howlOpen`), and **kill the adds
first** (the pack and the Herd Bulls: the testers' target rule lists them first while they live). The night-testers
session writes the rules in `tools/nightrun/` and `autopilot.lua`; each boss's stage in the night run then proves them.
A planted check (a mechanic warned on a tester that stands still) must fail, so the proof is real.

## Floor 1

### Gate Hound (field boss; 4,000 health, speed 150)
**Today:** melee up to 180; a bite of 80-160 on everything within 2 tiles (25% each 2 s); calls 3 Meadow Wolves (10% each
2 s); every 20 s a howl hits the ring 2 tiles out for 120-220 (0.6 s of red smoke), and a pillar between you and him
shelters you.
**Proposed (four):**
1. **The Howl (dodge, its own):** kept, every 20 s. Orange on the ring 2 tiles out, 2.0 s; step in to his side, out to 3,
   or behind a pillar. Ignored: 120-220 (a level-12 to 15 fighter loses half its health).
2. **Lunge (get away):** every 15 s at the furthest player: an orange lane from him to them, 2.0 s, then he leaps down it
   and bites where he lands for 100-180. Step out of the lane sideways.
3. **Scorch Circle (close in):** at 50% and 25%: teal on the tiles next to him, 3.0 s, then fire on everything from 2 to 5
   tiles out for 90-150. Ignored by a ranged player: one hit of a third to half its health.
4. **Call the Pack:** the random wolf calls go; at 66% and 33% he howls and three Meadow Wolves run in from the gate. While
   they live he hits 20% harder (a red shimmer on him). Kill the wolves.
Paid for by: the random calls and half of the radius-2 bites go (the bite only while nothing is being warned).

### Axe-Lord of the Stair (floor boss; 60,000 health; a raid: Jay's six at about 5 minutes is the target)
**Today:** melee up to 230; a 3-tile line of 90-240 (25% each 2 s); calls 2 Ruin Sentinels (10% each 2 s); every 6 s a red
mark under one random player for 150-260 (phase 2 adds the tile east of it); at 60% four Ruin Sentinel guards; below 25%
the curved blade and every 6 s a 3-tile line toward the furthest player for 220-360.
**Proposed (four):**
1. **Marked Cleave (dodge):** replaces the random mark, every 8 s (was 6): orange on a 3x3 under a random player, 2.0 s,
   150-260. Ignored by a level-30 caster: half its health to dead in one.
2. **Come Closer (close in; phases 2 and 3, every 30 s):** he plants the axe and yells "Come closer!": teal on every tile
   within 2 of him (24 tiles, room for eight), 3.0 s, then a shockwave over the rest of the hall for 180-280. Ignored by
   the back line: most of a caster's health, each time.
3. **Whirl (get away; every 30 s, 15 s after Come Closer, so the party must read which):** orange on every tile within 2
   of him, 3.0 s, then a spin of 250-400. The tank steps out too and keeps him with Rally Cry, which reaches 3 tiles.
   Ignored: a level-30 Vanguard loses half its health or more; a caster dies.
4. **The Stair Cut (its own; phase 3, replacing the line at the furthest):** the hall is cut in diagonal stripes like the
   Stair's steps. Three waves, 4 s apart: the coming stripes orange, the stripes between them teal, 2.0 s, 200-320 on the
   orange. Each wave moves the stripes one step, so the party steps diagonally down the "stair" three times.
The guards at 60% stay (Jay liked the fight with them); the random Sentinel calls go. Paid for by: the random marks
every 8 s, not 6, and no melee or line attack while a big mechanic winds up.

### Sluice Warden (Underkeep Wing 1 mini-boss; 2,600 health; one or two at level 30 to 40)
**Today:** melee up to 150 and poison; an earth shot of 60-160; every 14 s a flood over two rows in every three within 6
tiles for 90-160 (1 s of water), every third row dry.
**Proposed (two):**
1. **The Flood (dodge, its own):** kept: the flooded rows orange, the dry rows teal, 2.0 s (was 1 s).
2. **Undertow (close in):** at 50%: teal on the tiles next to him, 3.0 s, then the water pulls on everyone farther out:
   70-120 and a slow for 3 s. Paid for by: the earth shot only while nothing is warned.

### Drain Matron (Underkeep Wing 2 boss; 9,000 health; a party at level 45 to 55)
**Today:** melee up to 300 and poison; an earth shot of 150-350; every 16 s the drain sickness on a random player other than
her target: green rings on them for 5 s, then a burst of 180-300 on everyone within 2 tiles of them (not the carrier).
**Proposed (two):**
1. **Drain Sickness (get away, its own):** kept, but the carrier's 5x5 is drawn orange for the 5 s, so the others see
   where not to stand; the carrier walks away from the party, as the testers already do.
2. **Silt Bloom (dodge):** every 20 s, three 3x3 pools of silt under three players, orange, 2.0 s, 120-200 and poison.
   Paid for by: her earth shot drops from 25% to 15%.

### The hidden and named mini-bosses (Old Tusk, Hollowfang, Briar Mother, the Drowned Warden, Ironpurse, The Unfinished)
**Today:** monster attacks only, nothing warned. **Proposed (one each, its own):**
- **Old Tusk:** *Gore Charge*: an orange 6-tile lane at the furthest player, 2.0 s, then he charges it for 120-200.
- **Hollowfang:** *Pounce*: orange 3x3 under its target's back line player, 2.0 s, 100-160; it lands there.
- **Briar Mother:** *Thorn Ring*: orange ring 2 to 3 tiles out, teal at her feet, 3.0 s, 90-150 and poison (close in).
- **The Drowned Warden:** *Tide Pull*: teal tiles next to him, 3.0 s, then everyone farther out is pulled two tiles toward
  him and takes 80-130 (close in).
- **Ironpurse:** *Caltrops*: four 2x2 orange patches, 2.0 s, then they stay on the ground 10 s and hurt 30-50 a step.
- **The Unfinished:** *Collapse*: orange on every tile within 2 of him, 3.0 s, 140-220 (get away).
Paid for by: their area attack's chance drops by a third.

## Floor 2

### Horn Brute (field boss; 36,000 health)
**Today:** melee up to 230; every 14 s (9 s below 35%) a charge down a 10-tile lane at the furthest player 3+ away, 240-380,
stunned 5 s and taking 1.5x if he hits a wall; every 17 s a stamp, a 3x3 around every player, 140-220 (1.2 s); at 70% and
35% he calls Horned Grazers, and at 35% he speeds up.
**Proposed (four; the first three are his today, re-warned):**
1. **The Charge (get away, its own):** kept: the lane orange, 2.0 s. Stand with a wall behind you to stun him.
2. **The Stamp (dodge):** kept: each 3x3 orange, 2.0 s (was 1.2 s).
3. **Bull Rush In (close in; at 50% and 20%):** teal on the tiles within 2 of him, 3.0 s, then his horns sweep everything
   farther out for 160-240. Ignored by a level-50 caster: half its health.
4. **The Herd:** kept as it is (kill the grazers).
Paid for by: the stamp every 20 s, not 17.

### Crowned Aurochs (floor boss; 110,000 health; about eight at level 55)
**Today:** melee up to 290; a sweep 3 tiles in front every 7 s (200-320); a 3-wide charge every 15 s (300-460); at 65% two
Herd Bulls (he takes half damage while one lives) and a stampede of rows and columns every 18 s (260-400, 1.5 s); at 30% he
speeds up, quake rings out from him every 10 s (180-240, 0.7 s apart), charges every 10 s and sweeps every 6 s.
**Proposed (four; most are his today, re-warned):**
1. **Stampede (dodge, its own):** kept: the bands orange, the rows between teal, 2.0 s.
2. **The Charge (get away):** kept: the 3-wide lane orange, 2.0 s; pillars still stop it.
3. **Crown's Shadow (close in; phase 2 and 3, every 30 s):** teal on the tiles within 2 of him, 3.0 s, then his crown
   flares over the rest of the hall for 200-300. Ignored by the back line: half a level-55 caster's health.
4. **Quake Rings:** kept, each ring orange as it comes, the first 2.0 s after the yell; the gap between rings stays.
Paid for by: the sweep every 9 s, not 7 (6 s below 30% becomes 8 s).

### Floor 2's elites (Greymane, the Hive Regent, Scarback) and roamers (Old Bellwether, Sunscale)
**Today:** monster attacks only. **Proposed (one each, its own):**
- **Greymane:** *Pack Howl*: orange ring 2 tiles out, 2.0 s, 60-100 (step in or out).
- **The Hive Regent:** *Swarm Cloud*: three orange 3x3 clouds, 2.0 s, poison 40-70.
- **Scarback:** *Ambush Mark*: orange on the tile under the furthest player, 2.0 s, then two Hill Cutthroats appear there.
- **Old Bellwether:** *Bell Charge*: an orange lane, 2.0 s, 80-140.
- **Sunscale:** *Sun Glare*: teal at its feet, 3.0 s, then fire over everything 2 to 4 tiles out for 70-120 (close in).

Left out on purpose: the eight Dusk elites (they have a trick each already, Floor 1's last levels) and the Underkeep's
other rooms.

## Order of building, and checks

1. The helper (`SpireBoss.telegraph`) with its in-game tests, and the pilot marks for danger and safe tiles.
2. The Axe-Lord first (Jay's ask), then the Gate Hound, Horn Brute and Aurochs, then the mini-bosses.
3. For each boss: in-game tests for its timings and tiles; a played fight on a test copy with a party that answers and one
   that does not (the numbers above must show), on the existing boss review cases; the night testers' rules and a
   planted check; the translated yells; `tools/balance.py --check` unchanged (no health or damage numbers change).
4. Effects 417 and 418 are already in the game; the effect viewer strip of each warning is looked at before Jay sees it,
   and a short GIF of the Axe-Lord's four goes on the approvals page.
