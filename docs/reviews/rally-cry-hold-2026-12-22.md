# Rally Cry, the tank's challenge (played 2026-12-22)

Jay, 2026-12-22: "i think we will need to have some form of challenge spell ... the challenge spell would probably be the much better option".

**How it was played:** two real level 40 characters on a test copy (never the live server). A hitter stands next to the monster, which is already attacking the hitter. The tank stands one tile further off, so the hitter is the nearest player. The tank casts Rally Cry once, or every 4.2 s. Each second the monster's target (whom it attacks) and follow (whom it walks to) are read, for 30 s. Run it with `tools/ai4_review.py --only "TAUNT once"` or `--only "TAUNT spam"`, plus `--foes 0-3` and so on to play four monsters at a time.

## Before the change

- **The monster turned but did not walk to the tank.** In most cases it stayed beside the hitter, aimed at a tank two tiles away. A melee monster then hit nobody, so the old Rally Cry only "dropped aggro".
- **A boss with its own target changes went back to the nearest player** about 11 s after one cast (Twin Fang Warden).
- **The first cast sometimes did nothing.** Played: the game's nearby-creatures list missed a monster that had just appeared and not yet moved. The same list also named rats 8 tiles away for a radius of 3.

## The change

- **Rally Cry is now the engine's own challenge** (the one behind Tibia's exeta res): the monster turns, walks to the caster, and its own target changes stop for the hold.
- **A Lua hold backs it up.** Five times a second, a challenged monster looking elsewhere is turned back, until the hold ends. In the played runs it turned the Axe-Lord back 2 to 28 times per run.
- **Nearby monsters are read tile by tile**, not from the nearby-creatures list.
- **The numbers:** hold 6 s, cooldown 4 s (unchanged), 40 mana, radius 3. A Vanguard casting on cooldown always has 2 s to spare.
- **The hold ends early** when the caster dies, logs out, goes more than 8 tiles away or to another floor, or steps onto a protection-zone tile.
- **The same challenge is used by** Iron Bastion (its 6 s), the Standard of Defiance (3 s per pulse), Aegis Ascendant's pulse (6 s) and the hired shieldbearer's taunt.
- **It affects only wild monsters.** Never a player (so nothing in PvP), never a companion, never any other summon.

## After the change

| Monster | One cast | Cast on cooldown, 30 s |
|---|---|---|
| Bristle Boar (Floor 1 camp) | turns and walks to the tank within 1 s; keeps the tank the whole 30 s | held 28 of 28 s |
| Old Bristleback (Floor 1 elite) | the same | held |
| Gate Hound (Floor 1 field boss) | holds 6 s, then its own target change takes it back to the hitter | held |
| Axe-Lord of the Stair: private hall, public room, open ground | held; in one private-hall run it turned 4 s late, then held the rest | held in all three |
| Ruin Sentinel (the Axe-Lord's guard) | held | held |
| The Oathkeeper, Bramblejaw, Drain Matron | held | held |
| Herd Bull (Floor 2 camp), Scarback (Floor 2 elite) | held | held |
| Horn Brute (Floor 2 field boss), Crowned Aurochs (Floor 2 boss) | held | held |
| The Underkeeper, Twin Fang Warden, Vault Warden | first runs read "gone" after 2 to 6 s: the boss had killed both test characters between the test's one-second heals (a death log, added 2026-12-23, names the boss as killer every time); the boss itself never left. With boss-proof health for the test characters: | held 28 of 28 s, all three |

**Immunity:** no Floor 1 or Floor 2 boss or guard is immune. None of them picks its own target in script. The Floor 3+ bosses do: the "bounce" patterns in `bosses_floors.lua` jump the boss's attention to a random player every 10 s, marked as Jay's favourite fight. A bounce still wins over the challenge for that moment, and the next Rally Cry takes the boss back.
