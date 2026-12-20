# Night run proofs (`night.py prove`)

Each proof puts one tester in a prepared state on the night server and checks one behaviour through the real path (design 14.1). States are prepared in the night server's own database while the proof character is offline; each line says how. Pictures stay on Jay's PC in `.local/nightrun/proofs/`.

| Proof | Result | When | Minutes | Why |
|---|---|---|---|---|
| found_weapon | **PASS** | 2026-12-20 17:51 (b6883e9c) | 4.8 | worn: leather helmet, backpack, leather armor, jagged sword, leather legs, leather boots, torch, item 23396; equip notes: equip: put on Average jagged sword  (left 26 over 14); wand of decay worn: False; Next line 'Next: tier 1 is ready at Weaponsmith Garrick (3 rough Hearth Shards, 500 gold); then hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow.'; tier 1 on the jagged sword: True [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; level set to 24; bank 2000 gold; placed at (1232, 1285, 7); loot taken out of the backpack; removed items 3031, 3035, 3043; added 1 x item 7774, 1 x item 3072, 10 x item 16124, 8 x item 3035; hands emptied, a plain sabre put in the left hand] |
| resupply | **PASS** | 2026-12-09 08:57 (4c6e191c) | 6.6 | went to town (carrying too much); health potions 0 -> 25 (wants 25), bank 1500 gold at the start, none carried [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; level set to 14; bank 1500 gold; removed items 266, 236, 239, 268, 237, 238, 3031, 3035, 3043] |
| weapon10 | **PASS** | 2026-12-08 23:22 (98792e46) | 3.2 | Next line after the visit: 'Next: collect 3 more rough Hearth Shards for tier 1 (any Floor 1 hunting ground).' [prepared on the night server (database, character offline): copied from Pilot Dusk Ranger; level set to 10; forgot saved progress spirebound.gear_main_1] |
| yard | **PASS** | 2026-12-09 01:02 (332f1d2c) | 7.0 | class 1 (client number), at (1232, 1285, 7), level 2 after 4 minutes [prepared on the night server: a new level 1 character as the website makes one (database insert)] |
| ground_choice | **PASS** | 2026-12-08 23:36 (56a999f9) | 8.7 | chose The Bandit Road (levels 19-27) at level 20; one lap gained 4560 experience [prepared on the night server (database, character offline): copied from Pilot Dusk Arcanist; level set to 20; loot taken out of the backpack; added 15 x item 266, 30 x item 268] |
| give_up | **PASS** | 2026-12-08 23:40 (52760003) | 4.5 | deaths at Wolf Copse this proof: 1; left it: True; next choice Sproutling Glade [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 9; loot taken out of the backpack; removed items 266, 236, 239, 268, 237, 238; one earlier death there seeded in the tester's memory] |
| sell_bank | **PASS** | 2026-12-08 23:47 (78749eb8) | 6.5 | loot stacks 28 -> 0; bank 100 -> 957; coins carried after: 0 [prepared on the night server (database, character offline): copied from Pilot Dusk Ranger; bank 100 gold; removed items 3031, 3035, 3043; added 20 x item 9668, 5 x item 9640, 3 x item 3738, 6 x item 3035] |
| tier | **PASS** | 2026-12-09 08:50 (4c6e191c) | 4.3 | Next line before: 'Next: tier 1 is ready at Weaponsmith Garrick (3 rough Hearth Shards, 500 gold); then hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow.'; after: 'Next: tier 2 is ready at Weaponsmith Garrick (3 rough Hearth Shards, 1000 gold); then hunt Meadow Wolves in Wolf Copse (west), then report to Captain Dorrow.' [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; bank 1000 gold; removed items 3031, 3035, 3043; added 10 x item 16124, 8 x item 3035] |
| attack_one | **PASS** | 2026-12-08 23:57 (c2fd9caa) | 8.2 | single-target spells and skills used 84, kills 66; kit: attack [Volt Strike, Ember Strike] heal [Mending Spark] skills [] ally [] buff [] food [] [prepared on the night server (database, character offline): copied from Pilot Dusk Arcanist; level set to 12; loot taken out of the backpack; added 15 x item 266, 30 x item 268] |
| attack_three | **PASS** | 2026-12-09 00:07 (b20cf6af) | 10.0 | area spells used 4, kills 16; kit: attack [Frost Strike, Sapdrain, Thorn Strike, Hailshards, Frost Wave, Bramble Maw, Verdant Lash] heal [Dewfall, Mend Other, Verdant Surge] skills [] ally [Mend Other, Verdant Surge, Sanctuary Bloom] buff [] food [Hearth Ration] [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 21; loot taken out of the backpack; added 15 x item 266, 30 x item 268] |
| heal | **PASS** | 2026-12-09 00:20 (a2309982) | 13.3 | health 35% -> 100%; heal spells used 28; potions drunk 0 [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 15; health set to 35%; loot taken out of the backpack] |
| quest_step | **PASS** | 2026-12-09 00:21 (a2309982) | 1.2 | Hunter Brannoch: t / Hunter Brannoch: The Hall's armourer wants mole claws for rivets: they never rust. Twenty-five moles from Burrow Hills, north-east of town. Will you? Reward: 200 gold, 5,950 experience, the keepsake Mole-Claw Rivet. Say {yes} or {no}. / > yes / Hunter Brannoch: Thank you! It's in your quest log. [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard] |
| party | **FAIL** | 2026-12-09 00:21 (a2309982) | 0.0 | not built: the testers have no party behaviour yet (roadmap NR4), and a proof of four needs four client windows, which wait for a time Jay is away |
| f2_choice | not run | | | |
| f2_no_boss | not run | | | |
| f2_arrival | **PASS** | 2026-12-09 09:14 (4e79d557) | 4.5 | on the ledge: zone town (no fights), engine protection zone False; after the walk at (2168, 1222, 7), 0 tiles from the temple, 1 minutes [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; level set to 42; placed at (2061, 1239, 7); loot taken out of the backpack; added 15 x item 266, 30 x item 268, 2 x item 11454] |
| f2_town | **PASS** | 2026-12-09 09:03 (4c6e191c) | 4.6 | loot 22 -> 0; potions 0 -> 47; Verdant Waycrystals 2; Banker Hollis said a balance of 5460 [prepared on the night server (database, character offline): copied from Pilot Dusk Arcanist; level set to 45; bank 4000 gold; placed at (2168, 1222, 7); loot taken out of the backpack; removed items 266, 236, 239, 268, 237, 238, 11454, 3031, 3035, 3043; added 12 x item 11684, 6 x item 9651, 4 x item 12312, 6 x item 3035] |
| f2_crystal | **PASS** | 2026-12-09 09:04 (4c6e191c) | 0.9 | after one step at (2168, 1222, 7) with 1 Verdant Waycrystal(s) left [prepared on the night server (database, character offline): copied from Pilot Dusk Ranger; level set to 50; placed at (1232, 1285, 7); loot taken out of the backpack; added 15 x item 266, 30 x item 268, 2 x item 11454; it remembered being a Floor 2 climber] |
| f2_quests | **PASS** | 2026-12-09 09:05 (4c6e191c) | 1.5 | asked a giver: True; in progress after: ['Highrest: Fleece Count'] [prepared on the night server (database, character offline): copied from Pilot Dusk Mystic; level set to 40; placed at (2168, 1222, 7); loot taken out of the backpack; added 15 x item 266, 30 x item 268, 2 x item 11454] |
| f2_stable | **PASS** | 2026-12-09 13:25 (9e9f5572) | 11.5 | saddled: True; Wyn's board shown: True [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; level set to 44; placed at (2168, 1222, 7); loot taken out of the backpack; removed items 3031, 3035, 3043; added 15 x item 266, 30 x item 268, 2 x item 11454, 5 x item 3035] |
| gold_change | **PASS** | 2026-12-09 17:31 (e8f4bbc9) | 1.6 | gold coins 100 -> 0, platinum 0 -> 1; ['rightclick: used on the spot'] [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; placed at (1232, 1285, 7); loot taken out of the backpack; removed items 3031, 3035, 3043; added 100 x item 3031] |
| gold_selfuse | **PASS** | 2026-12-09 15:36 (2b932cb1) | 1.5 | gold coins 100 -> 0, platinum 0 -> 1; ['Changed into 1 platinum coin.', 'You see a plate shield (Def:17).\nIt weighs 65.00 oz.\nDropped by Ruin Sentinels (The Old Quarry, The Fallen Bastion).', 'You see a leather armor (Arm:4).\nClassification: 1 Tier: 0.\nIt weighs 60.00 oz.'] [prepared on the night server (database, character offline): copied from Pilot Dusk Vanguard; placed at (1232, 1285, 7); loot taken out of the backpack; removed items 3031, 3035, 3043; added 100 x item 3031] |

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
