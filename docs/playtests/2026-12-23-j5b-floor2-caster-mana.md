# J5b: is a Floor 2 caster's mana burn ridiculous? (2026-12-23)

**No. On Strider Flats the Arcanist earns back about three quarters of what it drinks once the loot it sells and the
mana potions it finds are counted. That is a smaller loss, by share, than the one Jay accepted on Floor 1 (Q154). No
question for Jay; nothing changed.**

Source: round 9 (`docs/playtests/2026-12-23-floor2-round9.md`), the Arcanist at level 40 on Strider Flats, three runs of
about 13 minutes, 99 to 128 kills a run, 82 to 106 strong mana potions drunk (108 gold each: 8,900 to 11,400 gold), 4,400
to 6,600 gold in coins looted. The report did not count dropped items. This note counts them.

## What a Dust Strider drops, priced in Highrest

From `server/data-spirebound/monster/floors/f2_dust_strider.lua` (the loot rate is 1, so the chances are as written),
priced at Highrest's outfitter where it buys the item, at the junk trader otherwise:

| Drop | Chance | Sells for | Worth a kill |
|---|---|---|---|
| gold and platinum coins | always (1-100), 0.33% | | 50.8 |
| strider plume | 12% | 40 | 4.8 |
| morning star | 0.5% | 800 | 4.0 |
| brass armor, chain helmet, hat of the mad | 0.75%, 1.5%, 0.5% | 38, 11, 33 | 0.6 |
| wyvern fang, double axe, war hammer, starstorm wand, springsprout rod | about 0.3% each | 74 to 470 | 1.2 |
| **items sold** | | | **10.7** |
| strong mana potion (drunk, not sold) | 8% | saves 108 | 8.6 |
| strong health potion | 8% | no shop buys it | 0 |

The coins line (50.8 a kill) matches the report's 4,400 to 6,600 a run, so the model and the run agree.

## The net, a run

| | Fewer kills (99) | More kills (128) |
|---|---|---|
| coins | about 5,000 | about 6,500 |
| items sold | about 1,060 | about 1,370 |
| mana potions found (8 and 10) | about 860 | about 1,100 |
| **earned** | **about 6,900** | **about 9,000** |
| mana potions drunk | 8,900 (82) | 11,400 (106) |
| **net** | **about −2,000** | **about −2,400** |

Taking the report's worst ends together (least coin, most potions) gives about −5,100; the best ends give about +200.
The middle: **about −2,200 a run, about 10,000 gold an hour, with about 78% of the spend earned back.**

## Against what Jay accepted

- Floor 1 (Q154, 2026-12-09, testers at level 20): casters spent 3,400 to 7,800 an hour on mana and earned 1,200 to 3,700,
  so they earned back **35 to 47%**. Jay: "kinda ok with casters losing money on mana. as long as the burn isnt
  ridiculous. these classes are much easier to hunt solo and hunt large masses." It comes back to him only if the burn
  grows.
- Floor 2 now: **about 78%** earned back (55 to 100% across the runs' ends). The burn has shrunk as a share, not grown.
- In gold an hour the loss is bigger (about 10,000 against 2,200 to 4,100 on Floor 1), because the Arcanist kills 460 to
  590 an hour on the Flats, two to almost three times the plan's 216 (`BALANCE.md`). It gets that much more experience
  for it. The loss is about one hour of the plan's Floor 2 income (11,000) per hour hunted, as Floor 1's was.
- The tester drinks whenever its mana is under half and holds Mana Ward all the time, so a careful player drinks less.
  The figures above are the high end.

## What would make it ridiculous (when to come back)

If a later run shows a Floor 2 caster earning back **under about 35%** (worse than the Floor 1 burn Jay accepted), or a
loss of more than about two hours of the plan's income for each hour hunted, it goes to Jay as a question with numbers.
The night run keeps reporting spend against earnings.

## Limits

- One ground, one level, three runs. The Mystic on Blighthive Gully (32 to 34 kills a run) was not priced: its round 9
  line has no potion count. It goes in the next round's report.
- Items are priced at the best Highrest buyer. A player who sells only to the junk trader gets less for the morning star
  (100, not 800): that is 3.5 gold a kill less, about 74% earned back instead of 78%.
