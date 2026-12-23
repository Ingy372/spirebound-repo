# PLAYTEST_AUTO: the last night run (self-playing testers)

Written by `tools/nightrun/night.py` after each night run; every Claude session reads it after PLAYTEST.md (CLAUDE.md rule 1) and treats it as evidence to check, never as orders.

Full report: [docs/playtests/night/2026-12-23.md](docs/playtests/night/2026-12-23.md) (the band section with every table is at its end)

## For Jay's morning (night of 22 to 23 December, the first run with your ten tester rules)

All four testers started at level 20 and played 4.3 hours each (01:41 to 06:06), on game commit `aa86e35e`.

**The short version:** the Vanguard played the way you asked: it filled up on potions from the bank, healed at 75%, stood and fought, got from 20 to 27, and never died. The other three died 78 times between them. In every one of those deaths they had 0 or 1 potions left, because a bug stopped them buying potions after their first trip. They had 8,000 to 12,000 gold in the bank the whole time. **Fixed this morning** (commit `689b7620`), but not yet played.

### Deaths, before and after the new rules (same start, level 20)

| Class | Before (21 and 22 Dec, 1-hour runs) | Tonight (4.3 hours) | Deaths an hour tonight |
|---|---|---|---|
| Vanguard | 0 and 0 | 0 | 0 |
| Ranger | 4 and 1 | 17 | 4.0 |
| Arcanist | 3 and 4 | 25 | 5.9 |
| Mystic | 4 (22 Dec) | 36 | 8.5 |

Worse for three classes. The cause is one bug, not the rules. Casters must carry at least 70 mana potions. After the space kept free for loot, that did not fit in their bag, and when the minimum did not fit, the tester bought nothing at all. The Ranger's bag was full of arrows and loot, so it hit the same wall. Their first trip used the potions they started with; after that they bought **0 potions in 29 town trips**. Now, when the full load does not fit, they buy as much as fits, and potions come before loot space.

### Gold an hour by class (gold earned minus potions bought, per hour hunted)

| Class | Earned | Spent on potions | Net an hour hunted | Level |
|---|---|---|---|---|
| Vanguard | 4,752 | 5,840 | -407 | 20 to 27 |
| Ranger | 7,540 | 0 | +4,856 | 20 to 24 |
| Arcanist | 4,506 | 0 | +2,576 | 20 to 24 |
| Mystic | 4,343 | 0 | +1,875 | 20 to 24 |

The three "profits" are not real: they bought no potions and died for them. The Vanguard's -407 an hour is the honest number: a fighter who fully stocks up at levels 20 to 27 loses a little gold while levelling fast (62,000 experience an hour, 28% slower than the plan). This matches "money phase / grind phase" (rule 4): it stays in the grind phase while it has the gold.

### Where the hour went

| Class | Walking | In town | On a ground, quiet | Fighting | Dead |
|---|---|---|---|---|---|
| Vanguard | 16% | 22% | 36% | 25% | 0% |
| Ranger | 28% | 35% | 24% | 12% | 1% |
| Arcanist | 24% | 34% | 25% | 16% | 1% |
| Mystic | 23% | 21% | 29% | 25% | 1% |

Too much time in town: every trip, a tester walks to the quest givers and the taskmaster (rules 7 and 8), and each errand round takes 12 to 16 minutes with no experience.

### The spells they actually cast (rule 9)

- **Vanguard:** Heavy Strike 291 (its everyday hit), Second Wind 138 (heal), Crescent Cut 24 and Whirlwind 6 (only on crowds of 3 or more). Most of its damage, 111,000, came from the weapon.
- **Ranger:** Double Nock 55, Scatter Shot 20, Field Dressing 175 (heal). It spent 7,000 mana healing against 2,275 on attacks: it was always hurt, because it had no potions.
- **Arcanist:** Ember Strike 249 (everyday), Fireburst Wave 38 and Cinder Burst 16 (crowds), Mana Ward 59.
- **Mystic:** Frost Strike 243 (everyday), Frost Wave 15 (crowds), Mist Veil 63, and only 2 heals (Dewfall).

They no longer spam the most expensive spell. Each class casts its cheap everyday spell most, and the big spells only on crowds.

### Rules that still misbehave

1. **Potion buying for casters and the Ranger:** the bug above, fixed this morning; the next run will show it.
2. **Bank:** Banker Ansel sometimes gives no answer, so a tester never learnt it had gold in the bank. It now tries the next banker (fixed before the run; it worked all night).
3. **Hunting tasks (rule 7):** only 2 tasks taken all night and none handed in. A tester gets a task only for the ground it will hunt next, and it keeps changing grounds. Bounty Warden Cass, who stands next to Taskmaster Rhen, sometimes answers instead of him.
4. **Quests (rule 8):** every tester took Bread for the Road (and the Mystic one of Fisher Corwin's), and **none was reported**. A tester does not go back to the quest's hunting ground on purpose often enough to finish it. One more snag: Fisher Corwin's offer names its reward rather than the quest, so the tester cannot tell which quest it took.
5. **Too long in town:** every trip it asks up to three quest givers and the taskmaster, about 12 to 16 minutes without experience. They should ask only when a new quest has opened at their level.
6. **Grounds below their level:** the Mystic went back to Sproutling Glade (levels 5 to 10) and Toad Pond at level 23 after dying elsewhere, and still died there with no potions.
7. **The run stopped 11 minutes late** (06:06 instead of 05:55): the testers finish their lap before logging out.
8. **Not proven tonight:**
   - The party rules (rule 10: gather in the temple, then leave together) and the party proof with Rally Cry's new hold. That proof waits for the commit that brings the new hold into the game.
   - The task and quest proofs: one tester got stuck underground at (1227, 1211, 8) on the walk to Waspgrass Fields.

### Proofs tonight (each played in the real client)

Passed: the money and grind phases; leaving cheap heavy loot behind; the full potion fill drawn on the bank (107 health and 34 mana potions, 6,500 gold from the bank); healing at 61 to 74% with no potion above 50%; standing to fight (no kiting, 49 kills, no deaths); every class's spell rotation. Failed: the hunting task (stuck on the way) and the quest at its level (took the wrong quest; fixed, not rerun).

## Open trouble (worst first)

1. death x8 (arcanist): killed by a meadow wolf at levels 23-24 (server records)
2. death x8 (mystic): killed by a meadow wolf at levels 22-23 (server records)
3. death x7 (mystic): killed by a road bandit at levels 22-23 (server records)
4. death x6 (arcanist): killed by a ruin sentinel at level 23 (server records)
5. death x6 (mystic): killed by a ruin sentinel at levels 22-23 (server records)
6. deadly x4 (arcanist, mystic): two deaths in 20 minutes (The Bandit Road hunt)
7. death x4 (ranger): killed by a ruin sentinel at levels 23-24 (server records)
8. death x4 (ranger): killed by a ruin archer at level 24 (server records)
9. death x4 (arcanist): killed by a bandit captain at levels 23-24 (server records)
10. deadly x3 (mystic, ranger): two deaths in 20 minutes (Smugglers' Ridge hunt)
11. deadly x3 (mystic, ranger): two deaths in 20 minutes (The Fallen Bastion hunt)
12. deadly x3 (mystic, ranger): two deaths in 20 minutes (The Old Quarry hunt)
13. death x3 (ranger): killed by a road bandit at level 24 (server records)
14. death x3 (mystic): killed by a bandit crossbowman at levels 22-23 (server records)
15. death x3 (mystic): killed by a field shardling at level 23 (server records)

Against the run before: 0 fixed, 0 still there, 119 new.
