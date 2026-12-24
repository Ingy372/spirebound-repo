# Bullrun Canyon hunted by a party of three (R13b), 2026-12-24

**In short: yes, a real party of three at the posted level can hunt it.** Played sensibly (going home while there are
still potions) the party came back alive from ten trips of ten, over the middle of the west side, the north-west and
both southern corners. On the seven southern trips, where it was measured, it came home between even and 3,600 gold
ahead of its potions. A party that never goes home dies:
three hunts of three. Nothing in the game was changed, and there is no number I would change.

The first six hunts are in the middle of this note, the two southern corners (played later the same night) come first.

## Corner by corner

| Corner | Trips | Deaths | Lowest health (Vanguard / Ranger / Mystic) | Potions used up, in gold | Gold brought home | Left over for the party |
|---|---|---|---|---|---|---|
| South-west | 4 | 0 | 58 / 69 / 100% | 6,264 to 11,145 | 6,732 to 12,735 | -86 to +1,590 |
| South-east | 3 | 0 | 66 / 69 / 100% | 3,888 to 5,292 | 5,671 to 8,045 | +1,783 to +3,617 |
| West middle and north-west | 3 | 0 | 69 / 55 / 100% | see "Potions against gold" | not measured | not measured |

**Each southern trip** (the party goes home by the night testers' rule, 9a6cb419: the Vanguard at half its mana potions)

| Trip | Gate to gate | Kills | Potions drunk (mana / health) | Potions used up | Gold home | Left over | Dropped in all |
|---|---|---|---|---|---|---|---|
| South-west, set-up trip | 6.4 min | 148 | 71 / 2 | 6,818 | 6,732 | -86 | 10,542 |
| South-west 1 | 9.6 min | 259 | 130 / 4 | 11,145 | 12,735 | +1,590 | 19,934 |
| South-west 2 | 6.1 min | 136 | 68 / 0 | 6,264 | 7,846 | +1,582 | 10,834 |
| South-west 3 | 6.5 min | 156 | 71 / 0 | 6,912 | 7,246 | +334 | 11,118 |
| South-east 1 | 7.2 min | 79 | 41 / 0 | 3,888 | 5,671 | +1,783 | 5,981 |
| South-east 2 | 10.0 min | 119 | 55 / 0 | 4,428 | 8,045 | +3,617 | 8,933 |
| South-east 3 | 8.9 min | 116 | 55 / 2 | 5,292 | 7,861 | +2,569 | 9,049 |

- **Potions used up** is what left the party's own stock, at shop prices. It also drinks the potions the monsters drop,
  which cost it nothing. **Gold home** is coins and monster parts in the bags after the trip; dropped gear is extra.
- **South-west:** the thick of the canyon, up to 25 in sight. It pays thinly, and only because loot is left behind: the
  Vanguard's 20-slot backpack kept filling with stacks of 100 gold faster than the tester changed them to platinum. The
  set-up trip, the one just under zero, changed only half as many. If everything dropped were carried, potions would be
  56 to 65% of it.
- **South-east:** quiet, monsters in view well under half the time. The corner itself has one pack that returns every
  450 seconds, so most kills were at its mouth. The easiest and best-paying spot for a party of three.
- One more south-west trip was thrown out: the test client had old art, met a spell effect it did not know, and froze in
  the middle of the fight. With today's art it did not happen again in four trips.

Played in the real client on a test copy of the committed game (c6343ac9; ce143aae for the southern corners), with Challenge as the Vanguard's taunt and the
rule that it is cast only when needed (d1f4feb8). Vanguard, Ranger and Mystic, all level 56, in Floor 2's class gear: the
smallest party the canyon is posted for. The Vanguard carried 80 strong health and 40 strong mana potions, the Ranger 80
and 80, the Mystic 80 health and 150 strong mana. Tool: `tools/ground_hunt.py canyon`, with `--home 15` for the trips.

## The first six hunts

The Vanguard went to the west middle and the north-west (the map's spot names, "nw" and "ne", do not follow the
compass; an earlier version of this note called them the two northern corners). These ran on the old art too, without a
freeze.

### Three hunts that never leave

| Run | Deaths | Vanguard's mana potions gone after | Lowest health until then (Vanguard / Ranger / Mystic) | First death |
|---|---|---|---|---|
| 1 | 3 | 6.4 min | 80 / 70 / 100% | 8.5 min later |
| 2 | 3 | 6.1 min | 76 / 65 / 100% | 6.7 min later |
| 3 | 3 | 6.6 min | 72 / 55 / 100% | 5.7 min later |

- **While the Vanguard had mana** the party killed 32 to 36 a minute, usually with about 10 to 16 monsters in view.
- **Once it was gone** its area attacks all but stopped, monsters came back faster than they died, and 30 to 39 stood in
  view. The other two drank everything they had, and each member died within about 20 seconds of its last health potion.
- The testers had no rule to go home, so they stood there until the end. A player would have left.

### Three trips that walk home once a member is down to 15 potions

The same party, supplies and ground: only the walk home is new.

| Trip | Deaths | Lowest health (Vanguard / Ranger / Mystic) | Kills | Vanguard's mana potions: turned home with, at the gate with |
|---|---|---|---|---|
| 1 | 0 | 88 / 62 / 100% | 193 | 15, 4 |
| 2 | 0 | 85 / 59 / 100% | 223 | 10, 0 |
| 3 | 0 | 69 / 55 / 100% | 273 | 13, 0 |

Fifteen is about the least that works: two of the three trips reached the gate with none left.

### Potions against gold, the whole party

Strong health 115, strong mana 108, health 50 gold each. "Dropped" is coins and monster materials, not gear or potions.
Every potion drunk is charged here, also those the monsters dropped, so these six are harder on the canyon than the table
above.

| | Strong mana | Strong health | Health | Cost | Dropped | Difference |
|---|---|---|---|---|---|---|
| Run 1 | 238 | 184 | 80 | 50,864 | 32,850 | -18,014 |
| Run 2 | 241 | 188 | 80 | 51,648 | 30,228 | -21,420 |
| Run 3 | 226 | 181 | 80 | 49,223 | 24,581 | -24,642 |
| Trip 1 | 97 | 1 | 0 | 10,591 | 14,148 | +3,557 |
| Trip 2 | 106 | 14 | 0 | 13,058 | 17,640 | +4,582 |
| Trip 3 | 161 | 17 | 0 | 19,343 | 22,464 | +3,121 |

Read the gold as what fell, not what was earned: the test characters wore an 8-slot starter bag, which filled within a
minute or so, and most of the coins stayed on the ground. The southern trips used a real backpack.

## The Vanguard's mana

- While its potions lasted it spent 1,450 to 1,600 mana a minute in the three hunts. Over the whole of each trip, walk
  included, it was 1,060 to 1,410.
- Challenge was 13 to 18% of that (160 to 280 a minute). Nearly all the rest was damage spells, above all Whirlwind and
  Tremor Stomp. The taunt is not what empties the potions.
- It drinks about nine strong mana potions a minute, so 40 last six to seven minutes with the ones it finds. The 40 was
  this test's choice, not a rule of the game.

## Limits

- The middle of the north side (some five packs) was not a stop of its own. The true north-east corner has no packs.
- One level (56) and one make-up of party were tried.
- The night testers' Vanguard now goes home by mana too, at half its stock (9a6cb419).
