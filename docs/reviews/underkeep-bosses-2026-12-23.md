# The Underkeep's bosses get fights of their own (FB1), 2026-12-23

## Where each boss sits (read from the map, `maps/layout_floor1.py`)

| Boss | Wing | Opens with | Built here |
|---|---|---|---|
| Sluice Warden | Wing 1 (the den at its heart) | launch, once found | yes |
| Drain Matron | Wing 2 (its far south-east corner) | Floor 2 | yes |
| Vault Warden | Wing 5 | Floor 8 | no: waits for Floor 8's FX task (a line in ROADMAP) |
| The Underkeeper | Wing 6 | Floor 10 | no: waits for Floor 10's FX task (a line in ROADMAP) |

Their bodies, health and loot stay as `tools/gen_monsters.py` has them: Sluice Warden 2,600 health, Drain Matron 9,000.
Nothing of Jay's was changed. Each boss got one thing a party must answer (`scripts/spirebound/underkeep_bosses.lua`):

- **Sluice Warden, "opens the sluice"** (every 14 seconds while someone it fights is near): red marks on two rows of
  every three round it, and a second later the water rushes through those rows (90 to 160 water damage). Every tile is
  one step from a dry row, so the answer is to read the marks and step.
- **Drain Matron, "drain sickness"** (every 16 seconds): one climber, if possible not the one she is hitting, glows
  green; five seconds later it bursts and hits every *other* climber within two tiles (180 to 300 earth damage). The
  answer is for the marked climber to walk away. A lone climber is never hurt by it.

Every hit waits at least a second after its warning (the Floor 2 rule). The numbers are on the Floor 2 scale (Wing 1
one band lower) and marked Claude's call (QUESTIONS.md Q168). The self-playing testers know both: their dodge rule
steps off the flood's marks, and a new rule makes the sickness carrier walk away from the others
(`client/modules/game_autopilot/autopilot.lua`).

## What was played, on the test copy (`tools/ai4_review.py --only UK...`)

| Check | Result |
|---|---|
| A climber standing on a water row when the sluice opens | hit |
| A climber standing on a dry row | not hit |
| Drain sickness, everyone stays: carrier, a climber 1 tile from it, one 4 tiles away | only the near one is hit |
| Drain sickness, the carrier walks away | nobody is hit |
| **Sluice Warden killed by a pair at level 35** (Vanguard and Mystic) | killed in about 15 seconds; nobody died (least health 409 of 675); the flood fired once and hit the Mystic |
| **Drain Matron killed by four at level 50** (Vanguard, Blade, Arcanist, Mystic) | killed in about 20 seconds, three runs; nobody died in her fight (least health 502 to 695 of 900); the sickness fired once a run and burst on the others, who stood stacked. Her corner is now cleared of the wing's packs before the scene, after one run where a Chain Ghoul pack walked in and killed the party |

The test characters do not dodge, so both kills are the worst case: a party that answers the mechanics has it easier.
Both fights are short at their recorded health (15 and 20 seconds with test skills), so each mechanic shows once or
twice. Q168 asks whether that is right or the bosses should last longer.

## Wing 2, walked (it was dressed but never walked)

Wing 2 is one 60 x 40 stone hall behind a sealed door, opened when Floor 2 opens, with pillars, coal basins, cobwebs
and bones scattered through it, Vault Rat and Chain Ghoul packs (two spawns of each, four strong) and the Drain Matron
in the far south-east corner. The walk went from the door through the hall in six legs (rooms 1, 2, 3 across the north
half, 5 and 4 across the south, then the boss's corner), fighting what stood at each stop.

- **A duo at level 50** (Vanguard and Mystic), played first: the Mystic died to a Vault Rat pack in the third room when
  the two drifted apart; played again keeping together, both died in the fifth room to a Chain Ghoul pack with Vault
  Rats. On an earlier try the lone Vanguard reached the Matron's corner and she killed it. **Wing 2 is not a place for
  two at level 50**, which fits a boss sized for four.
- **The Matron's party, four at level 50** (Vanguard leading, Blade, Arcanist and Mystic keeping beside it, the
  marked climber stepping away from the drain sickness as the testers do): every room reached and every Vault Rat and
  Chain Ghoul pack beaten, the Vanguard and Blade never below about 70% health. The Matron notices a party in the fifth
  room (her corner is close to the south middle), so the route ends there. In her corner, after five rooms with no
  rest, the party lost both casters (the Arcanist to her, the Mystic to a Ghoul pack that followed them in) and the
  walk's time ran out with her still standing. A fresh party that starts at her corner kills her in about 20 seconds
  with nobody dying (above). **The lesson for players: clear the hall and rest before her corner.** Two earlier tries
  are worth knowing too: standing stacked (no answer to the sickness) the Arcanist died to her in three seconds, and
  with the route sending the leader away just as she noticed them, all four were lost.

How the walk is played limits it: the followers catch up with the leader at each stop, not while it walks, so on a
long leg (the 58 to 62 steps across to room 4) the leader can meet a pack alone. Over four runs of the party walk the
leader reached every stop alive in two, and died alone on that leg once (to a Chain Ghoul) and in the Matron's corner
once. The check (`UKWALK`) stays strict and can fail for that reason; read its line, not just PASS or FAIL.

Nothing in the hall blocked the way: every leg found a path (about 10, 31, 25, 58, 48 and 31 steps, door to corner).

## What the testers and checks cover

- `tools/ai4_review.py --only UK`: the flood (wet and dry rows), the sickness (stays and walks away, three places
  each), both kills at level, and the walk. Scene commands are `/uk` (`scripts/spirebound/dev_underkeep.lua`, test
  accounts only).
- In-game tests (`tests/test_underkeep_bosses.lua`): every flooded tile is one step from a dry one, the burst never
  hits its carrier or a lone climber, the warning is at least a second, both bosses carry their fight.
- The self-playing testers (`autopilot.lua`): "opens the sluice" is dodged by the marks; "spits drain sickness at"
  makes the named climber leave the others. Their route does not reach the Underkeep yet
  (`tools/nightrun/coverage.json`).
