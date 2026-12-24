# Bullrun Canyon hunted by a party of three (R13b), 2026-12-24

**In short: a party that walks home while it still has potions comes back alive. One that stays until they are gone dies,
every time.** Three hunts without leaving: nine deaths, the whole party each time. Three trips that turned home early:
no deaths. Nothing in the game was changed, and there is no question for Jay.

Played in the real client on a test copy of the committed game (c6343ac9), with Challenge as the Vanguard's taunt and the
rule that it is cast only when needed (d1f4feb8). Vanguard, Ranger and Mystic, all level 56, in Floor 2's class gear: the
smallest party the canyon is posted for. The Vanguard carried 80 strong health and 40 strong mana potions, the Ranger 80
and 80, the Mystic 80 health and 150 strong mana. Tool: `tools/ground_hunt.py canyon`, with `--home 15` for the trips.

## Three hunts that never leave

| Run | Deaths | Vanguard's mana potions gone after | Lowest health until then (Vanguard / Ranger / Mystic) | First death |
|---|---|---|---|---|
| 1 | 3 | 6.4 min | 80 / 70 / 100% | 8.5 min later |
| 2 | 3 | 6.1 min | 76 / 65 / 100% | 6.7 min later |
| 3 | 3 | 6.6 min | 72 / 55 / 100% | 5.7 min later |

- **While the Vanguard had mana** the party killed 32 to 36 a minute, usually with about 10 to 16 monsters in view.
- **Once it was gone** its area attacks all but stopped, monsters came back faster than they died, and 30 to 39 stood in
  view. The other two drank everything they had, and each member died within about 20 seconds of its last health potion.
- The testers had no rule to go home, so they stood there until the end. A player would have left.

## Three trips that walk home once a member is down to 15 potions

The same party, supplies and ground: only the walk home is new.

| Trip | Deaths | Lowest health (Vanguard / Ranger / Mystic) | Kills | Vanguard's mana potions: turned home with, at the gate with |
|---|---|---|---|---|
| 1 | 0 | 88 / 62 / 100% | 193 | 15, 4 |
| 2 | 0 | 85 / 59 / 100% | 223 | 10, 0 |
| 3 | 0 | 69 / 55 / 100% | 273 | 13, 0 |

Fifteen is about the least that works: two of the three trips reached the gate with none left.

## Potions against gold, the whole party

Strong health 115, strong mana 108, health 50 gold each. "Dropped" is coins and monster materials, not gear or potions.

| | Strong mana | Strong health | Health | Cost | Dropped | Difference |
|---|---|---|---|---|---|---|
| Run 1 | 238 | 184 | 80 | 50,864 | 32,850 | -18,014 |
| Run 2 | 241 | 188 | 80 | 51,648 | 30,228 | -21,420 |
| Run 3 | 226 | 181 | 80 | 49,223 | 24,581 | -24,642 |
| Trip 1 | 97 | 1 | 0 | 10,591 | 14,148 | +3,557 |
| Trip 2 | 106 | 14 | 0 | 13,058 | 17,640 | +4,582 |
| Trip 3 | 161 | 17 | 0 | 19,343 | 22,464 | +3,121 |

Read the gold as what fell, not what was earned. The Vanguard's gold pouch filled within a minute or so and most of the
coins stayed on the ground. Gold left in the pouch by earlier runs is the likely reason (not checked). A party's real
earnings are for the economy check (J5b).

## The Vanguard's mana

- While its potions lasted it spent 1,450 to 1,600 mana a minute in the three hunts. Over the whole of each trip, walk
  included, it was 1,060 to 1,410.
- Challenge was 13 to 18% of that (160 to 280 a minute). Nearly all the rest was damage spells, above all Whirlwind and
  Tremor Stomp. The taunt is not what empties the potions.
- It drinks about nine strong mana potions a minute, so 40 last six to seven minutes with the ones it finds. The 40 was
  this test's choice, not a rule of the game.

## Limits

- The trips reached the camp and the two northern corners. The southern corners were not hunted: a party would need
  about twice the Vanguard's mana potions to go round.
- One level (56) and one make-up of party were tried.
- The night testers' fighters go home by health potions only (`leave_below` in `tools/nightrun/head.py`). In a party
  the Vanguard should also go home by mana, or it will repeat the three hunts above.
