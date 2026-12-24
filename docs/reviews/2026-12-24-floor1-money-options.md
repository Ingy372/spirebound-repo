# Do Floor 1's grounds pay for a solo hunter's potions? (24 December, from the night run)

**The question.** Last night the Vanguard and the Ranger testers hunted Floor 1 alone from level 20. They lost gold on almost every ground. At the Bandit Road the Vanguard drank 3,608 gold of potions against 704 of loot. Are the grounds too stingy, or did the testers waste money?

**Short answer: mostly the testers.** The grounds drop what they were built to drop. The testers left most of it lying on the bodies, and they drink more than a careful player would.

## What the run really shows

- **The coins drop as planned.** Across 3,000 kills, every Floor 1 monster dropped within about 10% of the coins in our economy plan. A road bandit dropped 32.9 coins a kill (plan 33.5), a bandit captain 54 (plan 55.5), a ruin archer 46 (plan 44).
- **The testers left most of the coins behind.** Their gold bag filled up and they never swapped coins for platinum or banked them. The Vanguard saw "the container for gold is full" 691 times and picked up only part of the gold 36 times. Over the night its kills dropped about 32,500 coins, and it banked or carried about 9,100 of them (28%).
- **The "loot earned" column left coins out.** The table that showed 704 of loot at the Bandit Road counted only the items a shop would buy, never the coins. Coins are about four fifths of what a money ground pays.
- **They drink about twice what the plan allows.** A Vanguard hunting at level 20-30 drank about 4,300 gold of potions an hour; the plan says about 1,450. Part of that is a gap in the plan itself: it never counts the mana potions a Vanguard drinks for Heavy Strike and Second Wind (99 of them last night). Part is how the testers fight: they take every bandit at once.

## What a careful player earns and spends in an hour (from the economy generator)

Each cell reads: loot (coins plus what an NPC pays) / potions and ammunition the plan expects / profit / profit if they drink as much as last night's testers. The plan's numbers are for the middle level of each ground.

| Ground | Levels | Vanguard | Ranger | Arcanist or Mystic |
|---|---|---|---|---|
| Wolf Copse | 12-18 | 2,559 / 704 / +1,855 / -1,786 | 2,768 / 1,279 / +1,489 / -19 | 2,733 / 1,763 / +970 / -1,717 |
| Shard Fields | 17-24 | 6,452 / 523 / +5,929 / +2,107 | 6,988 / 1,100 / +5,888 / +4,201 | 6,893 / 1,523 / +5,370 / +2,443 |
| Smugglers' Ridge | 19-26 | 10,014 / 1,211 / +8,803 / +5,669 | 11,234 / 1,942 / +9,292 / +8,447 | 10,866 / 2,316 / +8,550 / +6,416 |
| The Bandit Road | 19-27 | 10,882 / 1,452 / +9,430 / +6,537 | 12,139 / 2,145 / +9,994 / +9,352 | 11,762 / 2,664 / +9,098 / +7,312 |
| The Old Quarry | 23-30 | 10,913 / 1,206 / +9,707 / +6,568 | 12,282 / 1,959 / +10,323 / +9,495 | 11,868 / 2,292 / +9,576 / +7,418 |
| The Fallen Bastion | 23-30 | 11,729 / 1,450 / +10,279 / +7,384 | 13,309 / 2,258 / +11,051 / +10,522 | 12,830 / 2,574 / +10,256 / +8,380 |

So even drinking like last night's testers, a player who picks up their coins makes 5,700 to 10,500 gold an hour on every level-20 money ground. Only grounds hunted far above their level (Wolf Copse at 20 and up) lose, and that is how it should be. Floor 1's target is about 7,000 gold an hour at the top (tools/balance.py). The money grounds already sit at or above it, and potions take 11 to 23% of the loot, well under the 60% limit.

## Three options

1. **Change nothing in the game; fix the testers and measure again.** The testers swap coins for platinum and bank them, count coins as earnings, and stop pulling whole camps. The Floor 1 targets are untouched. The risk is small: if a clean run still loses money, we come back with numbers we can trust.
2. **Also make the full gold bag harder to miss.** Change each stack of 100 gold coins into 1 platinum coin automatically when looted, and make the "gold container is full" warning stand out. Today the game only suggests right-clicking to change them. No price or drop changes, so the targets are untouched. Real players would actually collect the planned income instead of losing part of it to a full bag the way the testers did.
3. **Make potions cheaper or the grounds pay more.** For example, health potions from 50 to 40 gold, or 25% more coins on the level-20 money grounds. Cheaper potions save a careful Vanguard about 300 gold an hour (about 500 at the testers' rate). More coins would lift the Bandit Road's coins from about 8,600 to about 10,700 an hour, half again over the 7,000 target, a gold flood that would make Floor 2's prices too cheap. This changes numbers Jay set (Q154: "kinda ok with casters losing money on mana") and fixes a problem the evidence says isn't there.

**My recommendation: option 1 now, with option 2 as a small change for real players.** The grounds pay what they were planned to. The losses came from coins left on bodies and heavy drinking, both tester faults. Separately, the economy plan should count the Vanguard's and Ranger's mana potions so its spending column is honest; that changes no number in the game.
