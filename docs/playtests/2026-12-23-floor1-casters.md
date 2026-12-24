# Floor 1: why casters die at levels 20 to 30 (2026-12-23, NR16 and NF2)

**They die because they stay after their mana potions are gone, not because of the ground.** While a caster had mana, it
never fell below 89% health in the twelve full hunts below. All six deaths came one and a half to two and a half
minutes after its last mana potion, and none of the six trips that turned home in time ended in a death. Nothing in the game was changed.

Played on a test copy of the committed game, in the real client with real spells and potions (`tools/ground_hunt.py`).
Each caster was set up as the night testers' "real player" of its level: the Armoury pieces it may wear, a trained magic
level, the class weapon and robe at tier 2 (level 20) or 3 (level 28), and Jay's caster rule for potions: 4 health and 70
mana. No test command helped it inside. Only the surface was hunted: the party caves and the Quarry's Upper Cut were
left out.

## Hunting on until the end (about 15 minutes, five places)

| Ground | Caster | Hunts | Deaths | Lowest health with mana left | 70 mana potions lasted | Died after the last one |
|---|---|---|---|---|---|---|
| Smugglers' Ridge | Arcanist 20 | 3 | 0 | 93% | 14 minutes, or not used up | |
| Smugglers' Ridge | Mystic 20 | 3 | 1 | 100% | 10 minutes, or not used up | 156 s |
| The Old Quarry | Arcanist 28 | 3 | 2 | 95% | 9 to 11 minutes | 89 to 90 s |
| The Old Quarry | Mystic 28 | 3 | 3 | 89% | 9 to 10 minutes | 89 to 126 s |

A caster's life is its mana: the shield takes the blows, and the attack spells kill what stands beside it. Without mana
both stop at once, and four health potions last under two minutes.

## Going home in time (the Quarry, the ground with five of the six deaths)

The same casters, same bags, but each turned for the gate when it counted 20 mana potions or fewer (it counts about every 50 seconds).

| Caster | Trips | Deaths | Lowest health | Hunted until | Potions when it turned | Left at the gate |
|---|---|---|---|---|---|---|
| Arcanist 28 | 3 | 0 | 89% | the third spot, the ground's far end | 13 to 20 | 5 to 11 |
| Mystic 28 | 3 | 0 | 99% | the third or fourth spot | 17 to 20 | 8 to 19 |

The walk out cost up to 10 potions. An earlier form of this check walked home after the third spot whatever was left in
the bag: five of the six that count came out, and the sixth had drunk its last potion before it turned and died 94 seconds later.

## So: tester or game?

- **The tester.** A player who sees the last ten potions go walks home. The night testers have done so since the evening
  of 2026-12-22 (they leave a hunt with a tenth of their mana potions
  left: 7 of 70). That is thin for the far end of the Quarry, where the walk out cost up to 10; 20 is safe. The one level 20 band hour played since then
  (2026-12-23 08:25) had one caster death (the Arcanist, to a field shardling, cause not looked into), against eight the day before.
- **The gates** of both grounds were quiet: within 12 tiles of one, a caster took one blow in all the hunts read. No spawn
  was moved.
- NR16's own test is not met by this: it asks for a level 20 and a level 28 band run with deaths under 4 an hour and
  the pace within 50% of the plan. The level 28 band has not been played since the testers learned to leave.
- NF2's own grounds (Burrow Hills and Wolf Copse at levels 11 to 12) were not hunted here.

## What mana costs (for the economy check)

One trip's 70 mana potions cost 3,920 gold and lasted 7 to 14 minutes. In gold coins the hunts brought in 1,000 to 2,200 on the
Ridge and 2,100 to 2,500 in the Quarry, plus one to six platinum coins (100 gold each) and gear to sell, which was not
counted. The economy plan allows a caster about 2,300 gold of supplies an **hour** on these grounds. This tester drinks
whenever its mana is under half and never saves a spell, so it is the dear end; in the 08:25 hour the night testers drank 38
(Mystic) and 90 (Arcanist) potions, 2,100 and 5,000 gold. The Arcanist is over the plan either way. Worth measuring in
the next band run before anything is asked of Jay.

## A fault in the test, found and fixed

One Quarry trip set out with 15 mana potions instead of 70: the character was still in the game from the run before and
saved its old bag over the new one. It died and does not count (and is left out above). The tool now waits until the server
has let the character go, and rejects a run that sets out with a short bag. Every other hunt here set out with 70.
The character's real potions, coins and places are in the client logs under `.local/r13b/` on Jay's PC.
