# PvP by zone, Floors 1 and 2: what the design says and what the game does (2026-12-22)

Played on a test copy (`/root/sbtest_q5`, its own ports and database) with two real level 40 characters per place.
- **Attacker:** a tier-5 sword at sword fighting 98, swinging with real attack packets.
- **Victim:** carrying ten ropes and wearing brass armor, brought down to 40 health so that one swing that lands kills.
- **Script:** `tools/ai4_review.py` (cases "PVP ..."); test commands `scripts/spirebound/dev_companions.lua` (`/ai4 pvp`).

**The big finding:** none of the game's own PvP rules held. They lived only in an EventCallback (`creatureOnTargetCombat`)
whose answer Canary 3.6.1 ignores, the same trap `lib/spirebound/hooks.lua` found for experience in November.
- **What got through:** a level 40 killed a level 15, a character in its first two hours, and a player in the Estates (a town) with real swings.
- **Fix:** `server/core-overrides/events/scripts/creature.lua` is Canary's own file with the PvP rules asked first, the way `party.lua` is already overridden.
- **Spells too:** a scripted hit, the path the game's spells take, is refused by the same check.

## The table (after the fixes)

| Place | Design says | Game does now |
|---|---|---|
| Town street, temple (protection zone) | no attacks of any kind (6.2) | no attack lands, no skull (engine's protection zone) |
| The Estates (town zone, no protection-zone tiles) | town: no attacks | **was:** killed, white skull, 1 unjust kill. **now:** refused, no damage, no skull |
| House (all floors) | houses are safe (6.2) | played 2026-12-23 on a town house (house 41): both inside (owner and a guest), victim inside with the attacker on the street at the door, and attacker inside with the victim at the door. In all three a real attack and a scripted 100 hit took no health; the house tiles read as protection zone. (The old test's teleport failed because it called a house function that does not exist; fixed.) The guest is now invited by name only, as a player does it ("House Visitor", replayed 2026-12-23: invited, inside, no harm); a guest list does not take a name with digits, which no player can have, so the numbered test bots were the only ones refused (`ai4_review.py --only GUEST`). |
| Guarded field | PvP possible; an unjust kill counts as 3 (straight to red) | kill lands; the attacker goes red at once (skull 4, 3 unjust) |
| Open ground | normal skull rules | kill lands; white skull, 1 unjust kill |
| Party cave (Smugglers' Cellar) | (its ground's tier: open) | as open ground |
| Contested (Watchtower approach) | kills not unjust, **no skull** | **was:** white skull (the engine's). **now:** kill lands, no skull, 0 unjust |
| Deadzone (Watchtower inner room) | as Contested | **was:** white skull. **now:** kill lands, no skull, 0 unjust |
| Boss room, every floor (played: Floor 1 private hall, Floor 2 underground) | **No PvP** (Jay, 2026-12-22: "i think there should be no PVP inside of a boss room. that doesnt make any sense and doesnt create any situations other than griefing") | nobody is hurt by real swings, a scripted hit (the spells' path), an area spell or a fire field; no skull, no unjust kill; the area spell still hurts a monster in it, and a heal lands. Control on open ground: every path hurts. Cases "BOSSPVP" |
| Any place, victim level 15 | newbie protection, everywhere | **was:** killed. **now:** refused |
| Any place, victim in their first 2 hours | protected regardless of level | **was:** killed. **now:** refused |

**What a death takes (open ground, level 40, Normal difficulty):**
- **No blessings:** the whole backpack (all ten ropes); the worn armour was kept in 9 of 10 deaths and lost once.
- **All blessings:** nothing lost; 7 of 8 blessings were left after the death.

**Companions:** never hit the victim (0 hits). A companion is never part of a player fight: it stands idle while its hirer
is in one, players can't hurt it, and its own hits only ever go to monsters.

**Boss rooms after Jay's ruling:** player damage is refused by the engine's combat check, and a second guard on every player turns any player-made damage to 0 when either player stands in a boss room (fields and delayed blasts included). The refusal says "Players can't fight each other in a boss room." (three languages).

**Not covered:**
- the 70% level-range rule, Sanctuary and guild wars (the rule code is the same function the fix now calls);
- the second and later deaths of a red-skulled player.
