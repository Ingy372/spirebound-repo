# Night run proofs (`night.py prove`)

Each proof puts one tester in a prepared state on the night server and checks one behaviour through the real path (design 14.1). States are prepared in the night server's own database while the proof character is offline; each line says how. Pictures stay on Jay's PC in `.local/nightrun/proofs/`.

| Proof | Result | When | Minutes | Why |
|---|---|---|---|---|
| resupply | **PASS** | 2026-12-07 11:58 (d243a0d9) | 7.2 | went to town (low on health potions); health potions 0 -> 25 (wants 25), bank 1500 gold at the start, none carried [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; level set to 14; bank 1500 gold; removed items 266, 236, 239, 268, 237, 238, 3031, 3035, 3043] |
| weapon10 | **PASS** | 2026-12-07 07:55 (e0605a20) | 1.3 | Next line after the visit: 'Next: collect 3 more rough Hearth Shards for tier 1 (any Floor 1 hunting ground).' [prepared on the night server (database, character offline): copied from Pilot Dusk Ranger; level set to 10; forgot saved progress spirebound.gear_main_1] |
| yard | **PASS** | 2026-12-07 10:20 (237a211d) | 4.8 | class 1 (client number), at (1232, 1285, 7), level 2 after 4 minutes [prepared on the night server: a new level 1 character as the website makes one (database insert)] |
| ground_choice | **PASS** | 2026-12-07 09:23 (237a211d) | 4.7 | chose The Bandit Road (levels 19-27) at level 20; one lap gained 3228 experience [prepared on the night server (database, character offline): copied from Pilot Dusk Arcanist; level set to 20; added 15 x item 266, 30 x item 268] |
| give_up | **PASS** | 2026-12-07 09:46 (237a211d) | 4.6 | deaths at Wolf Copse this proof: 1; left it: True; next choice Sproutling Glade [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 9; loot taken out of the backpack; removed items 266, 236, 239, 268, 237, 238; one earlier death there seeded in the tester's memory] |
| sell_bank | **PASS** | 2026-12-07 10:32 (60b6ec61) | 5.6 | loot stacks 64 -> 0; bank 100 -> 1176; coins carried after: 0 [prepared on the night server (database, character offline): copied from Pilot Dusk Ranger; bank 100 gold; removed items 3031, 3035, 3043; added 20 x item 9668, 5 x item 9640, 3 x item 3738, 6 x item 3035] |
| tier | **PASS** | 2026-12-07 10:27 (60b6ec61) | 1.8 | Next line before: 'Next: hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow.'; after: 'Next: hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow.' [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; bank 1000 gold; removed items 3031, 3035, 3043; added 10 x item 16124, 8 x item 3035] |
| attack_one | **PASS** | 2026-12-07 09:28 (237a211d) | 4.3 | single-target spells and skills used 26, kills 18; kit: attack [Ember Crown, Ember Strike, Volt Strike] heal [Mending Spark] skills [] ally [] buff [] food [] [prepared on the night server (database, character offline): copied from Pilot Dusk Arcanist; level set to 12; loot taken out of the backpack; added 15 x item 266, 30 x item 268] |
| attack_three | **PASS** | 2026-12-07 09:41 (237a211d) | 13.0 | area spells used 10, kills 23; kit: attack [Verdant Lash, Frost Strike, Sapdrain, Thorn Strike, Hailshards, Frost Wave, Bramble Maw] heal [Dewfall, Mend Other, Verdant Surge] skills [] ally [Mend Other, Verdant Surge, Sanctuary Bloom] buff [] food [Hearth Ration] [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 21; loot taken out of the backpack; added 15 x item 266, 30 x item 268] |
| heal | **PASS** | 2026-12-07 10:15 (237a211d) | 14.8 | health 35% -> 100%; heal spells used 21; potions drunk 0 [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 15; health set to 35%; loot taken out of the backpack] |
| quest_step | **PASS** | 2026-12-07 08:16 (dccd26d2) | 1.0 | Hunter Brannoch: t / Hunter Brannoch: The Hall's armourer wants mole claws for rivets: they never rust. Twenty-five moles from Burrow Hills, north-east of town. Will you? Reward: 200 gold, 5,950 experience, the keepsake Mole-Claw Rivet. Say {yes} or {no}. / > yes / Hunter Brannoch: Thank you! It's in your quest log. [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard] |
| party | **FAIL** | 2026-12-07 10:20 (290a031f) | 0.0 | not built: the testers have no party behaviour yet (roadmap NR4), and a proof of four needs four client windows, which wait for a time Jay is away |

## Status from the night-run session (2026-12-07, for the lead)

**Proofs: 11 of 12 pass.** The only failure is `party`: the testers have no party behaviour yet (NR4), and a proof of
four needs four client windows, which wait for a time Jay is away. So NR8 stays open until NR4.

What the proofs found (reported to the lead before anything was fixed):
- `sell_bank` failed: creature loot (rat tails, slime, herbs) is bought only by Trader Osric upstairs in The Hearth, and
  the tester never went there. Tester fixed (it now climbs to Osric and sells); proof passes (64 stacks sold, bank
  100 -> 1,176). Game question recorded as **NF7** (can a new player find out about Osric?).
- `tier` failed: the Next line puts any open quest step before a ready tier, and the tester only followed that line.
  Tester fixed (it reads the Upgrade window's tier and shards and goes to Garrick); proof passes. Game side recorded
  as **NF6** (the Next line should also mention a ready tier). `upgrade_view.lua` was not touched.

**NR9 (pre-check, no wasted hours, frozen game):** built. A run exports one commit (`git archive`, a copy) to
`.local/nightrun/frozen/<commit>`; the night server, the client's modules and the testers' code and walking map all come
from it, and the report's "Can this run be trusted?" block names that commit. A 15-minute pre-check comes first: every
tester must have a class, buy potions when it runs low, have the level 10 weapon at level 10 (or a passing weapon10
proof), and gain a level (experience, from level 15 on). Stall rule: 30 minutes of play without level or quest progress
changes content; a second stall sends the tester back to town resupplied; each noted once. More than three deaths in one
ground within an hour ends that ground for the run. Checked: the planted run (`--plant no-potion-seller`, Alchemist Ivo
and Quartermaster Bryn moved out of reach) refused to start with "Ranger: bought no potions" (report
`2026-12-07_1037.md`). The clean pre-check (Vanguard and Ranger, two windows) passed: report `2026-12-07_1200.md`. On the way it found a real tester fault: with 660 gold the Ranger spent everything on arrows and bought no potions; the tester now shares its money out (food, a few health potions, arrows at most two fifths, mana for casters, then the rest). Also noticed, not yet fixed: the Vanguard never casts its heal Second Wind (weighed 329 times), and a tester got stuck in the Wolf Copse cave at (1074, 1283, 8).

**NR10 (runs from a set level):** built: `night.py run --from-level N --hours 1` sets the testers to level N in the
night server's database first and keeps the climb's clock out of it; the report shows the band's hours beside the plan's.
Its three one-hour runs (levels 10, 20, 28) need four windows for an hour each, so they wait for a lead's word and a
time Jay is away. Not ticked.

**NR11 (testers keep up with the game):** done. `night.py selftest` (now also in `tools/test_boot.sh`) fails when the
tutorial has a gate the testers cannot pass, when an NPC asks a question with {choices} none of which the testers can
answer, or when Captain Dorrow can offer a weapon kind the testers have no answer for. It plants a new gate and a new
question every time and must catch both. Three NPC menus the testers rightly skip are listed with their reasons
(bounties, tasks, the kennel keeper).

No long run has been started. Everything ran on the night server with at most two minimised client windows, each
closed after its check.
