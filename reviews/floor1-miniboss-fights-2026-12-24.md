# Floor 1's hidden mini-bosses, fought at their posted level (2026-12-23 and 24)

Real game clients on a test copy, never Jay's server. Runner: `tools/miniboss_play.py`. Roadmap PL2. No numbers were changed. This file does not say where the bosses are (that is in the GM notes).

**In short**
- With the old boss rules every class beat every one of the four bosses alone at the posted level, except the Ranger against Old Tusk (died in both tries). Every pair or group at its posted level won, and nobody died in a fight that counts.
- With the new warned attacks (commit ebdafae1) no solo class is clearly worse off, and the Ranger now beats Old Tusk.
- The Vanguard lost both "after" fights against Old Tusk because of a fault in our tester, not because of the boss (see "The tester fault").

## Solo at the posted level, before and after the warned attacks

Each cell: time of each fight; lowest health; health potions drunk. "Before" is the game as copied at 16:51 on 23 December, "after" is commit a9f3bd44.

| Boss (level) | Class | Before | After |
|---|---|---|---|
| Old Tusk (15) | Vanguard | won 4 of 4: 78, 50, 84, 68 s; 63 to 67%; 7 to 13 | lost 2 of 2 (tester fault, 258 and 308 s); **with the fault worked round: won 3 of 3: 60, 60, 78 s; 66, 65, 68%; 5, 4, 7** |
| Old Tusk (15) | Ranger | **lost 2 of 2**: 8 s (boss at 86%), 34 s (boss at 31%) | won 2 of 2: 92, 80 s; 45, 46%; 9, 9. Worked round: 48 s; 47%; 6 |
| Old Tusk (15) | Arcanist | won: 36, 38 s; 79, 61%; 0, 2 | won: 42, 44 s; 100, 100%; 0 |
| Old Tusk (15) | Mystic | won: 40, 46 s; 100, 47%; 0, 2 | won: 50, 50 s; 100, 68%; 0 |
| Hollowfang (18) | Vanguard | won: 26, 28, 24 s; 65, 83, 70%; 1, 2, 3 | won: 36, 32 s; 80, 70%; 1, 2 |
| Hollowfang (18) | Ranger | won: 18, 18 s; 65, 50%; 3, 4 | won: 24, 26 s; 47, 45%; 2, 4 |
| Hollowfang (18) | Arcanist | won: 26, 24 s; 100, 100%; 0 | won: 28, 30 s; 100, 100%; 0 |
| Hollowfang (18) | Mystic | won: 26, 26 s; 82, 93%; 0 | won: 38, 40 s; 100, 100%; 0 |
| Briar Mother (20) | Vanguard | won: 56, 46 s; 67, 67%; 4, 3 | won: 38, 36 s; 70, 65%; 2, 2 |
| Briar Mother (20) | Ranger | won: 26, 24 s; 45, 50%; 2, 2 | won: 28, 30 s; 54, 38%; 2, 2 |
| Briar Mother (20) | Arcanist | won: 24 s; 100%; 0 | won: 30, 26 s; 100, 100%; 0 |
| Briar Mother (20) | Mystic | won: 58, 56 s; 100, 100%; 0 | won: 70, 56 s; 74, 100%; 0 |
| Drowned Warden (28) | Vanguard | won: 160, 112 s; 65, 65%; 22, 11 | won: 266, 82 s; 65, 66%; 21, 7. Worked round: 140, 166 s; 65, 65%; 10, 17 |
| Drowned Warden (28) | Ranger | won: 32, 38 s; 30, 43%; 6, 5 | won: 36, 42 s; 51, 36%; 6, 6 |
| Drowned Warden (28) | Arcanist | won: 36, 34 s; 69, 61%; 0, 2 | won: 34, 36 s; 100, 100%; 0 |
| Drowned Warden (28) | Mystic | won: 48, 50 s; 100, 92%; 0 | won: 52, 48 s; 78, 100%; 0 |

Reading it: fights against Old Tusk and Hollowfang take casters 4 to 14 s longer, because they step aside, and they are hurt no more for it. The Drowned Warden costs a Vanguard about the same as before.

## Small groups at the posted level (before the warned attacks only)

| Boss (level) | Group | Time | Lowest health |
|---|---|---|---|
| Old Tusk (12) | Vanguard + Mystic | 40, 42 s | 98, 69% |
| Old Tusk (12) | Ranger + Arcanist | 20, 20 s | 45, 100% |
| Hollowfang (14) | Vanguard + Mystic | 26 s | 95% |
| Hollowfang (14) | Ranger + Arcanist | 18 s | 46% |
| Briar Mother (16) | Vanguard + Mystic | 36, 38 s | 91, 91% |
| Briar Mother (16) | Ranger + Arcanist | 22 s | 97% |
| Drowned Warden (22) | Vanguard + Mystic + Ranger | 42 s | 89% |

In one more Old Tusk fight (level 12) the Ranger died, bare-handed by a test fault, and the Arcanist finished him alone.

## The tester fault

When a tester steps off a marked tile it first tells the server to stop following (`cancelFollow` in `client/modules/game_autopilot/autopilot.lua`). The server takes that as "stop attacking" as well, while the client goes on showing the attack. The tester attacks again only when a spell is refused; out of mana it casts none, so it stood beside Old Tusk without a blow for minutes (his health froze at 564 and 797).

How sure: on the test copy the target was lost at every step aside, about 1.9 s before Old Tusk's charge landed, and the fight was won in 60 s when the copy handed the target straight back (the "worked round" results). The older server source we keep (`legacy/`) clears the attack in the same function; the source of our present engine was not checked. A player who steps aside with the arrow keys sends no such message. The same lines are in the testers' other dodges, so boss fights by testers since 8 December may read worse than the bosses are. The fix is open as NR17.

**Fixed 2026-12-24 (NR17).** The first fix (ddcfa11e) kept the target but undid the step: 13 of 13 charges hit. The second (56c0575f) no longer sends "stop following" during a fight. On a plain test copy a level 15 Vanguard then won 3 of 3 against Old Tusk (168, 168, 210 s), was hit by 2 of 42 charges and never lost its target. Every boss's latest result: `docs/playtests/2026-12-24-pl2-boss-table.md`.

## Findings

1. A hidden boss that beats someone keeps its wounds for good: Old Tusk stood at 6% for ten minutes and the next character killed him in 4 s. Already fixed when this was written (de43ad39): a boss nobody has fought for 60 seconds is whole again. The test copy these fights ran on did not show it. Q195 is closed.
2. Arcanists and Mystics are hardly hurt by any of the four, in fights of 24 to 70 s. Question Q196.

## What does not count, and limits

- Withdrawn from earlier reports: Old Tusk against the Arcanist (it was level 28), the Drowned Warden against the Mystic (it was level 20), Old Tusk against the Mystic in 16 s (he began at 31%), every solo Vanguard fight before 16:51 (testers shut their own backpack and drank no mana, fixed in 9547c5f3), and every Ranger fight where the quest bow did not fit the full pack. The runner now marks such fights as not valid.
- One to four tries a cell: this shows a large change, not a small one.
- Skills are estimates from the night testers. The quest gear is the class's own at tier 1 (below level 18), 2 (below 25) or 3. Testers play by simple rules; the Ranger trades blows more than a person would.
- "After" also holds everything else committed that evening, and the testers' own rules changed at 18:27 and 18:59.
- To test one boss after another the copy lets them rest 45 s (5 s in the earlier fights), not 1 to 3 hours.
