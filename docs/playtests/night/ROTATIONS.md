# How the testers cast (generated)

*Made by `tools/gen_rotation.py` from the game's spell table. Jay, 2026-12-22: "i dont want them just spamming the best most expensive spell ... figure out a pretty good idea of what players would probably do".*

Every class, every fight:

1. **Keep the heal (and the mana shield) affordable.** Mana for one heal is never spent on attacks.
2. **One monster:** the weapon or wand, a free skill when ready, and the everyday spell on cooldown. The big spell only on a boss, an elite, or a fight that has lasted over 10 seconds. No spell once the monster is under a quarter of its health (the weapon finishes it).
3. **Three or more monsters in reach:** the area spell that does the most damage for its mana across the monsters it would hit, not the biggest one.
4. **Buffs:** only in a long fight or a boss fight.
5. **Low on mana** (under the heal plus a third of the pool): weapon only until it comes back by itself. Mana potions are drunk for the heal and the shield always; for speed only on a grind-phase trip, or when the fight is going badly (under half health, or three monsters on it). In the money phase they are not drunk for speed.
6. **Party:** the Vanguard stands next to the boss and casts Challenge (exeta res) as its hold runs out, then fights; the healers heal (the tank first, under 90%); the others wait for the tank's first Challenge before touching the boss.

The spells by level (everyday, big, area; damage for mana compared at a typical skill, Claude's estimate):

## Vanguard

| From level | Everyday (one monster) | Big (bosses, long fights) | Area (3 or more) |
|---|---|---|---|
| 5 | Heavy Strike | - | - |
| 10 | Heavy Strike | Rending Blow | - |
| 15 | Heavy Strike | Rending Blow | Crescent Cut |
| 40 | Heavy Strike | Rending Blow | Crescent Cut, Earthsplitter |
| 50 | Heavy Strike | Rending Blow | Crescent Cut, Tremor Stomp, Earthsplitter |

## Ranger

| From level | Everyday (one monster) | Big (bosses, long fights) | Area (3 or more) |
|---|---|---|---|
| 5 | Piercing Shot | - | - |
| 10 | Piercing Shot | Double Nock | - |
| 15 | Double Nock | - | - |
| 20 | Double Nock | - | Scatter Shot |
| 50 | Double Nock | - | Scatter Shot, Lance Shot |

## Arcanist

| From level | Everyday (one monster) | Big (bosses, long fights) | Area (3 or more) |
|---|---|---|---|
| 5 | Ember Strike | - | - |
| 15 | Ember Strike | - | Fireburst Wave |
| 20 | Ember Strike | Ember Barrage | Fireburst Wave |
| 25 | Ember Strike | Ember Barrage | Fireburst Wave, Repulse, Arc Beam |

## Mystic

| From level | Everyday (one monster) | Big (bosses, long fights) | Area (3 or more) |
|---|---|---|---|
| 5 | Frost Strike | - | - |
| 20 | Frost Strike | Hailshards | - |
| 40 | Frost Strike | Hailshards | Tidecrash |
