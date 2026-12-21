# Gold sinks: item repairs and travel fees between the floor towns (roadmap R10b, 2026-12-21)

DESIGN.md 10 lists "travel fees" and "repair costs" among the ways gold leaves the game (Claude's call on the sink list). R10 built most sinks and left these two. This note says what each would be, what is built now, and what waits for Jay (Q160).

## What already takes gold out

Blessings, house rent and the housing ladder, NPC supplies (potions, ammunition), Waycrystals, the Works projects, Dusk writs, meals, guild and war fees, skull fines and the shops' one-way prices (no shop buys anything back for what it charges). `tools/balance.py` prices each from the floor's hunting income and fails the build when one falls out of line.

## 1. Travel fees between the floor towns: built

**What a climber faces.** Walking the stairs between floors is free and stays free (the tower is meant to be climbed). The quick way between towns is a Waycrystal (Jay, Q94/Q95): each floor's crystal takes you to that floor's town from anywhere, priced at about 4 minutes of that floor's hunting (Floor 1: 150 gold, Floor 2: 730). Highrest's Runewright already sold both Floor 1's and Floor 2's crystals, so the fare home could be bought in Highrest. Hearthgate's Runewright sold only Floor 1's, so the fare up had to be bought in Highrest on an earlier trip.

**Built (2026-12-21).** Every town with a Runewright sells the crystal of every such town (`FARE_TOWNS` in `tools/crystals.py`: Hearthgate and Highrest so far), at that floor's own price. A crystal for a floor that is not open yet is refused when used, as before. Nothing new to learn and no new system (Q58: fewer, clearer systems): the fare is the crystal Jay designed.

**Counted.** `tools/balance.py` checks that each town's Runewright sells every fare-town crystal at the price its floor's income gives (`fare_problems`), and BALANCE.md's Waycrystal section lists the fares. Proven with a real character: it buys the Verdant Waycrystal from Runewright Mael in Hearthgate and is carried to Highrest by one (`tools/loadtest.py review --only R10b`).

**Later.** When a town above Floor 2 gets its own Runewright, its floor joins `FARE_TOWNS` and every Runewright sells its crystal too.

## 2. Item repairs: waits for Jay (Q160)

Tibia has no wear on weapons and armour, and Spirebound's gear already has a lot to look after (tier, quality, familiarity, awakening, ascension). A repair cost only works as a sink if gear wears out, and wear is a chore: players hate watching a durability bar, and Jay has said he is not a fan of crafting-style upkeep (2026-11-23, Q57). Three ways it could go:

- **A. No repairs (recommended).** Gear never wears. The sinks above already take out what the plan needs (BALANCE.md shows no floor flooding with gold), and the next floors' Waycrystals, houses and Works scale with income on their own.
- **B. Wear only from death.** A death leaves the Spirebound pieces you wore "battered" (5% less power) until the Weaponsmith or Armourer mends them, for about 5 minutes of that floor's hunting per piece. Nothing wears in normal play, so it is a cost of dying, not a chore; Hardcore and Death Game already cost more on death, so it would apply on Normal only.
- **C. Tibia-style charges.** Only the few items that already wear out with use (rings, amulets) are refilled at a shop instead of bought again. Small, but adds a step for no new fun.

**Recommendation: A.** If later measurements show gold piling up on a floor, B is the one to build, and its numbers would come from `tools/balance.py` like every other price.
