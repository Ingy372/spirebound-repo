# Three open checks: what the plan says, what we measured (24 December)

Three tasks stay open until either the numbers sit inside the plan or Jay accepts them. Below, each has a small table: the plan's figure, the measured figure and its date, and whether it is inside the plan's limit. Every figure outside its limit, or that can't be judged yet, has two options and my recommendation. Nothing in the game has been changed.

## PT3: how fast a solo player levels, and Burrow Hills

| What | Plan | Measured (date) | Inside? |
|---|---|---|---|
| All of Floor 1 alone, level 1 to 35 | 12 hours of real play (the model's steady player: about 9.5) | Never timed end to end. A party went from level 3 to 19 in 2 h 45 min (party playtest, 26 Nov) | Can't tell yet |
| Vanguard, level 20 to 31 | 5.0 hours | 4.6 hours (night run, 24 Dec) | Inside (8% faster) |
| Ranger, level 20 to 26 | 2.4 hours | 4.6 hours (night run, 24 Dec) | Outside (90% slower) |
| Burrow Hills, experience an hour for a Vanguard at level 13 | about 53,400 (the levelling ladder's 9,000 base, give or take 10%) | about 82,500 with an efficient test character (28 Nov) | Outside (about 1.5 times) |
| Money at levels 7 to 9 | can buy a half-hour trip's potions | 0 to 6 gold (party playtest, 26 Nov), before the auto-loot and bank fixes; the model now passes this at every level | Jay accepted it (Q158, 22 Dec) |

**Burrow Hills, 1.5 times the plan.**
- *Option 1:* slow it down by a third: the moles come back after about 5 minutes instead of 3.5, or a few fewer moles.
- *Option 2:* accept it as Floor 1's fast ground. The plan assumes real players are about 40% slower than an efficient test character. At that pace Burrow Hills is about 49,500 an hour, right on the plan.

**My pick: option 2.** One fast ground is something players enjoy finding, and at a real player's pace it lands on the plan.

**The Ranger, 90% slower.**
- *Option 1:* measure again on the next clean night run. Last night the testers also left most of their gold on bodies, and their faults are being fixed.
- *Option 2:* raise the Ranger's damage now.

**My pick: option 1.** One run with known tester faults is not enough to retune a class. The level 1 to 35 timing also needs a fresh-character night run.

## NF2: Burrow Hills and Wolf Copse for solo Arcanists and Mystics

| What | Plan | Measured (date) | Inside? |
|---|---|---|---|
| Mystic in Burrow Hills at level 11-12 | no deaths-an-hour limit is written in `balance.py` | 40 deaths an hour (night, 6 Dec: no potions, and a tester that walked casters into melee) | Can't be judged (no limit, and the run had tester faults) |
| Arcanist and Mystic in Wolf Copse at level 12-13 | (no limit written) | 14 to 27 deaths an hour (night, 6 Dec, same faults) | Can't be judged |
| The same two grounds at levels 16 to 25 | (no limit written) | 0 to 7 an hour on most runs since 20 Dec; one Mystic run in Burrow Hills at about 23: 40 an hour (23 Dec, empty mana bag) | Mostly calm |

Nobody has measured these grounds at their posted lowest level since the tester fixes: the night runs now start at level 10 or 20 and skip past.

- *Option 1:* write a limit into `balance.py` (my suggestion: at most one death an hour for a careful solo caster at a ground's lowest posted level). Then have the night run do one stretch from level 11 with casters carrying potions, and change the grounds only if they break the limit.
- *Option 2:* accept the grounds as they are, and post "casters: bring a partner at 11 to 12" on the two grounds' signposts and in the hunting guide.

**My pick: option 1.** It's one evening of the testers' time, and it gives every later ground a number to be measured against.

## NR6: the Arrival Yard's rat cellar, the cheese gate, and money at levels 2 to 8

| What | Plan | Measured (date) | Inside? |
|---|---|---|---|
| (a) The rat cellar | a new player who fights as the yard teaches does not die | 36 rats beaten in 4 min, lowest health 134 of 150, with a real logged-in level-1 character (7 Dec) | Inside; Jay accepted it (Q158, 22 Dec) |
| (b) The cheese gate | eating the rat's cheese no longer keeps the loot gate shut | Changed and proved with a real character that beats a Pen Rat and eats the auto-looted cheese: gate open (21 Dec). No night run has passed the yard since. | Proved, not rechecked by a night run |
| (c) Money at levels 2 to 8 | a newcomer can stock half an hour of potions at every level to 10 | The economy model passes at every level (24 Dec, after today's change that also counts the mana potions Vanguards and Rangers drink) | Inside; Jay accepted it (Q158, 22 Dec) |

**The cheese gate's recheck.**
- *Option 1:* run one fresh-character night run (`night.py run --fresh`) that walks the yard, and close the task when the testers pass the gate.
- *Option 2:* take the real-character proof of 21 December as the recheck and close the task now.

**My pick: option 2,** with the fresh run added whenever the night run next starts from level 1. The proof already plays the real rat, the real auto-loot and the real gate.

## In short

| Task | What Jay is asked |
|---|---|
| PT3 | Accept Burrow Hills as the fast ground; leave the Ranger and the full level 1 to 35 timing to the next clean night runs |
| NF2 | Agree a limit of one death an hour for a careful solo caster at a ground's lowest posted level, then one measured run from level 11 |
| NR6 | Close it: (a) and (c) are accepted, (b) is proved with a real character |
