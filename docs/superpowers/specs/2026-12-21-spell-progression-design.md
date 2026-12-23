# Spell progression without sword skills (design, version 2; roadmap SP2, Q166)

Design only. Nothing in the game changes until the lead passes on Jay's go-ahead. Version 1 (2026-12-21, morning) is kept as Appendix A.

## 0. Jay's words (2026-12-21), which this version is built on

"for the spell system, work your magic. here are my stipulations. i want each class to receive spells at a different time, preferably that made sense. for example, mages reach tend to move to this training area at this time and this spell will suit it, where as rangers move to this area at this level, and this spell will be effective there. next i would like it where a player can unlock a spell and make a previous area more viable then the "new area" they just unlocked. not all the time, and the player will have to be sharp and notice it. the game shouldnt point it out. last, the spell system has to create a rush of dopeamine. the game should feel addictive and like they dont want to put it down because they want to see what the next weapon, the next spell effect, the next cool visual unlock, etc. do a little research into tibia ot spell systems and find out whats been successful and utter failures we know to avoid. i trust you with the rest."

The lead then put the direction to Jay (each class on its own clock tied to its grounds, sleepers at about one unlock in three or four, the merged unlock calendar, the unlock moment and the locked next entry, ranks for signature spells only, spells still unlocking by level with no seller). Jay, 2026-12-21: "sounds good to me on spells".

Three stipulations, then:

1. **Each class on its own clock**, each unlock arriving when that class reaches the ground it suits.
2. **Sleepers:** now and then an unlock makes an older ground better than the new one. The game never says so.
3. **The pull to keep playing:** always a next thing in sight, and each one worth seeing.

What version 1 got wrong against this: all four classes got their second attack at level 6 and new spells at nearly the same levels, placed by the calendar and not by where the class hunts.

## 1. What was learned from Tibia and from custom servers

**What works**
- **Milestone spells that change where you hunt.** In Tibia a sorcerer's or druid's first wave spell (level 18), the mass heal (36), the knight's all-round strike (35) and the great area spells (55 to 60) are levels players name and level toward, because each opens grounds that were not worth hunting the day before. (From my own knowledge of Tibia; the levels differ a little between versions, see the sources.)
- **Knowing the monster pays.** Picking the element a monster is weak to is the oldest skill in the game, and nobody is told: players find out and tell each other.
- **A small kit where every spell keeps a job.** OTLand's long thread on custom against original spells comes down on the side of a familiar, small set with good additions on top.
- **Spells that grow.** Servers that let a spell gain strength or a grander look kept old spells alive without adding buttons.

**What fails**
- **Many near-identical spells.** The same thread: servers with only custom spells mostly end up with "bland" ones and unbalanced classes; too small a set, and players press the same few attacks everywhere.
- **Dead spells:** a new spell that only replaces the last one.
- **Hotkey bloat:** more attacks than a hand can use.
- **Effects that fill the screen** and hide the fight.
- **One area spell that makes a whole ground harmless.**
- **Long empty stretches** with nothing new.
- **Hunting for an NPC to buy the spell.** Jay hit this in his first playtest; ours unlock by level and stay that way.

Sources: [OTLand: custom spells and vocations against original only](https://otland.net/threads/scratchall-custom-spells-vocations-vs-original-only.254891/), [OTLand: buying spells](https://otland.net/threads/buying-spells.272739/), [OTLand: global balance against custom](https://otland.net/threads/global-balance-vs-custom.285466/), [Tibia Wiki: spell list](https://tibia.fandom.com/wiki/Spell_List), [Minibia: spell list for Tibia 7.6](https://minibia.com/blog/complete-spell-list-tibia-76). These are forum opinions and fan pages, not studies.

## 2. Where each class hunts (what the clocks are set by)

Levels are each ground's posted range (`maps/floor1_plan.py`, `maps/floor2_plan.py`); types are `FLOOR1_HUNTING_PLAN.md` Part 10. All four share the Ratwarren (1 to 4), Toad Pond (3 to 7) and Sproutling Glade (5 to 10).

| Levels | Vanguard | Ranger | Arcanist | Mystic |
|---|---|---|---|---|
| 7 to 12 | Sproutling Glade, then **Boar Meadow** (9: lone boars that charge) | Glade, then Boar Meadow and Burrow Hills (slow moles) | **Waspgrass Fields** (7: clouds of weak wasps) | Glade and the fields, then Burrow Hills (11: long fights) |
| 12 to 19 | Wolf Copse (12: packs), the Bramble Run (14) | **Reedmarsh** (14: islands, water as the wall), Shard Fields (17) | Wolf Copse (12), the Bramble Run (14: thornsnaps hate fire) | **Thornsnap Hollow** (14: poison, rooted monsters), Shard Fields (17) |
| 19 to 30 | The Bandit Road (19), the Old Quarry (23) | Smugglers' Ridge (19), the Old Quarry or the Fallen Bastion (23) | The Bandit Road (19), the Old Quarry (23); not Shard Fields (shardlings resist energy) | Smugglers' Ridge (19), the Old Quarry (23) |
| 30 to 35 | The party caves, the Watchtower and the boss road, all four classes ||||
| 35 to 44 | Grazing Downs (35), Hornpath Ridge (40), **Ridgecat Crags** (42: tight trails) | Grazing Downs (35), Hornpath Ridge (40) | Grazing Downs (35), **Strider Flats** (37: flocks) | Grazing Downs (35), Hornpath Ridge (40) |
| 44 to 60 | Dustwind Steppe (46), Bullrun Canyon (52, party) | Dustwind Steppe (46), **Cutthroat Mesa** (48: ledges, long sight lines) | Dustwind Steppe (46), Bullrun Canyon (52) | **Blighthive Gully** (44: poison from range), the Steppe, the Canyon |

Bold is the class's own ground. The night testers' ground choices in NR10 and NR16 agree with this for levels 20 to 30 (the Vanguard and Arcanist on the Bandit Road and the Quarry, the Ranger and Mystic also on Smugglers' Ridge and Shard Fields).

What the monsters there are like, which the spells answer:
- **Many weak ones:** rats in clumps of 5 to 8, wasp clouds up to 9, strider flocks.
- **Packs that close in:** wolves in threes to fives.
- **Alone and charging:** boars, Ridge Cats.
- **Rooted or standing guard:** thornsnaps at bends, bandits at posts.
- **A shield wall with shooters behind:** ruin sentinels and archers, bandit crossbowmen.
- **Runs when hurt:** grazers.
- **Weak to an element today:** thornsnaps to fire (and no earth at all), shardlings to earth (and half energy), ruin sentinels and archers to holy; sentinels also shrug off a tenth of physical.

## 3. The four clocks

Each class's own spells, levels 1 to 60, each with why it arrives then. "Today" is its level in the game now. The six shared utilities (Kindle, Wayfinder, Cleanse, Skystep, Hearth Ration, Quickstep) and the style abilities are unchanged. Bold is a big moment.

### Vanguard

| Level | Spell | Today | What it does | Arrives now because |
|---|---|---|---|---|
| 1 | Heavy Strike | 1 | A hard blow on one monster | The Ratwarren: the first fights |
| 3 | Second Wind | 4 | Heals yourself | Toad Pond opens at 3 and toads hit harder; the class that stands in front heals before the others |
| 5 | Shield Bash | 12 | A blow that knocks the monster back a step and pins it for 2 seconds | Sproutling Glade at 5: sproutlings spit from four steps away; the bash pins one so it cannot back off |
| 9 | Rending Blow | 16 | A cut that leaves the monster bleeding | Boar Meadow at 9: lone boars with three times a sproutling's health; the bleed works while you trade blows |
| 12 | **Crescent Cut** | none | NEW. A wide cut across the three squares in front of you | Wolf Copse at 12: packs of three to five come at you from the front |
| 15 | Rally Cry | 20 | Every monster within 3 steps turns on you | The first party caves (the Molework, the Alpha's Den) are for levels 14 to 18; a tank needs it there, not at 20 |
| 18 | **Whirlwind** | 33 | A spin that hits everything next to you (still weak on purpose) | The Bramble Run's deep trails, where wolf packs close in from every side |
| 21 | Iron Reach | 22 | Pulls a monster up to 5 steps away to your side | The Bandit Road from 19: crossbowmen shoot from four steps and back away |
| 23 | Charge | 25 | A 3-step rush that ends in a ground shake | The Old Quarry at 23: a sentinel in front, archers behind; the rush reaches the archers |
| 26 | Bloodoath Strike | 28 | A blow that heals you for 40% of its damage | The Quarry's long fights against 300-health sentinels |
| 29 | Iron Hide | 30 | You take 30% less damage for 6 seconds | A level before the Watchtower and the floor's boss |
| 32 | **Earthsplitter** | none | NEW. A crack that runs five squares ahead and hits everything on it | The party caves and the Watchtower from 30: corridors, where a pack arrives in a line |
| 34 | Intimidate | 40 | Slows every monster within 2 steps | A level before the Grazing Downs (Floor 2, 35): grazers run when hurt; a slowed grazer does not get away |
| 38 | Sunder | 45 | Breaks armour: the monster takes more damage for a while | Hornpath Ridge at 40: a Herd Bull with 1,100 health ends every loop |
| 41 | Counterguard | 36 | Sends part of each physical blow back | Ridgecat Crags at 42, the Vanguard's own ground: tight trails, stand and trade blows |
| 45 | **Tremor Stomp** | none | NEW. A stomp that hits everything next to you and pins it for 1 second | Dustwind Steppe at 46: strider flocks scatter and come back; the stomp holds a flock still |
| 49 | Battle Hymn | 50 | A party buff | Parties form for Bullrun Canyon (52) |
| 53 | Heavy Strike learns Hew | none | UPGRADE, no new button. Heavy Strike hits a third harder on a monster below a third of its health | Bullrun Canyon: Stonehide Bulls with 720 health need a finish |
| 56 | Standard of Defiance | 55 | Plants a banner that strengthens the party around it | The Canyon's herds and the road to the Floor 2 boss |
| 60 | Guardian Stance | 60 | Players next to you take less damage | The Floor 2 boss |

20 unlocks. Longest wait between two of them: 4 levels. With the class's weapon and armour rungs counted in: 3 levels.

### Ranger

| Level | Spell | Today | What it does | Arrives now because |
|---|---|---|---|---|
| 1 | Piercing Shot | 1 | A hard shot at one monster | The Ratwarren: the first fights |
| 4 | Field Dressing | 4 | Heals yourself or a friend | Unchanged |
| 7 | Double Nock | 12 | Two quick arrows at one monster | Fast wasps and the last sproutlings: kill it before it reaches you |
| 11 | Recoil Shot | 18 | A shot that knocks the monster back | Boar Meadow and Burrow Hills at 9 to 11: boars charge, moles are slow; knock it back and keep shooting |
| 13 | Keen Sight | 13 | Shows hidden creatures within 6 steps | Unchanged |
| 14 | Snare | 20 | Pins a monster in place | Reedmarsh at 14, the Ranger's own ground: pin a snapper on its island and shoot across the water |
| 16 | **Scatter Shot** | 16 | A cone of arrows in front of you | Shard Fields at 17 and the marsh: monsters stand in pairs; the cone takes both |
| 18 | Piercing Shot learns Ambush | 22 | UPGRADE, no new button (Ambush Shot folds in). Piercing Shot hits harder on a monster nothing has touched yet | Smugglers' Ridge at 19: bandit guards stand still at their posts until you open on them |
| 22 | Tracker's Mark | 28 | The marked monster takes more damage | Bandit camps: mark the Captain (450 health) or the hexer that heals the others |
| 24 | **Ricochet** | 35 | An arrow that jumps on to nearby monsters | The Quarry and the Bastion at 23: archers stand in rows behind their sentinel |
| 25 | Disengage | 24 | A leap backwards | Sentinels hit for 70; get out of reach |
| 27 | Caltrops | 30 | A patch of ground that slows what walks on it | Sentinels are slow already; on caltrops they never arrive |
| 30 | **Radiant Shot** | 38 | A shot of holy damage | The Watchtower and the boss road from 30 |
| 32 | Swift Foot | 32 | A stronger haste | Unchanged |
| 34 | Breach Arrow | 34 | Opens a blocked way | Unchanged |
| 36 | Mercy Shot | 42 | Hits harder on a wounded monster | The Grazing Downs at 35: grazers run when hurt; this is the arrow that catches them |
| 41 | Camouflage | 50 | Invisible for a while | Hornpath Ridge at 40: walk past the Ridge Cats to the Herd Bull |
| 44 | **Sunburst Volley** | 45 | Holy arrows on the target and everything next to it | Dustwind Steppe at 46: strider flocks |
| 47 | **Lance Shot** | none | NEW. An arrow that flies through every monster in a line of seven squares | Cutthroat Mesa at 48, the Ranger's own ground: cutthroats line the ledges |
| 52 | Recoil Shot learns Hobble | none | UPGRADE, no new button. Recoil Shot also slows the monster by 40% for 4 seconds | Bullrun Canyon: a knocked-back bull comes straight back |
| 55 | Eagle Eye | 55 | A party buff | Unchanged |
| 58 | Rapid Volley | 60 | Several fast arrows at one monster. Double Nock becomes this spell: one button, not two | The Floor 2 boss |

22 unlocks. Longest wait between two of them: 5 levels. With the class's weapon and armour rungs counted in: 3 levels.

### Arcanist

| Level | Spell | Today | What it does | Arrives now because |
|---|---|---|---|---|
| 1 | Ember Strike | 1 | A fire hit on one monster | The Ratwarren: the first fights |
| 4 | Mending Spark | 4 | Heals yourself | Unchanged |
| 6 | **Cinder Burst** | none | NEW. A small fire blast on the target and the squares next to it | A level before Waspgrass Fields (7), the Arcanist's own ground: clouds of weak wasps. The first area spell in the game |
| 7 | Mana Ward | 7 | Mana shield (Jay: level 7, cheap) | Unchanged |
| 9 | Volt Strike | 12 | An energy hit on one monster | A second element: two elements in a row set off an Elemental Clash |
| 12 | Forked Arc | 16 | Lightning that jumps on to nearby monsters | Wolf Copse at 12: packs |
| 14 | **Fireburst Wave** | 18 | A cone of fire in front of you | The Bramble Run at 14: thornsnaps rooted at the bends take extra from fire, with wolf packs between them |
| 17 | Ember Barrage | 20 | Several fire bolts at one monster | Grey Alphas and, from 19, Bandit Captains: one big monster to burn down |
| 21 | Repulse | 38 | A ring of energy that throws monsters back | The Bandit Road: bandits reach you in a step; this buys the room a caster needs |
| 22 | **Arc Beam** | 23 | A line of lightning ahead of you | A level before the Old Quarry (23): a sentinel in front, archers behind, all on one line |
| 24 | Emberfield | 32 | Burning ground for a few seconds | The Quarry: slow sentinels walk through it to reach you |
| 26 | Gale Step | 26 | A stronger haste | Unchanged |
| 27 | Conjure Fire Rune | 27 | Makes a rune | Unchanged |
| 29 | Blink | 30 | A short teleport | A level before the Watchtower |
| 31 | Ember Strike learns Brand | 35 | UPGRADE, no new button (Searing Brand folds in). Ember Strike leaves the monster burning | The boss road: long fights against one monster |
| 34 | Conjure Barrier Rune | 34 | Makes a rune | Unchanged |
| 37 | Gravity Well | 42 | Drags monsters together | Strider Flats at 37, the Arcanist's own Floor 2 ground: pull a flock into one place, then the wave |
| 40 | Tailwind | 40 | Haste for the party | Unchanged |
| 43 | Conjure Strike Rune | 45 | Makes a rune | Fills the gap |
| 46 | Summon Ember Sprite | 50 | A summoned helper | Dustwind Steppe at 46: something else for the Cutthroats to hit |
| 49 | Static Field | none | NEW. Crackling ground, three by three, for 6 seconds | The Steppe's Cutthroat camps: they stand their ground |
| 52 | **Ember Barrage learns Comet** | none | UPGRADE, no new button. The last bolt of the barrage is a comet: one heavy hit | Bullrun Canyon at 52: Stonehide Bulls |
| 55 | **Stormcall** | 55 | A big ring of lightning around you | Unchanged: the Arcanist's first great spell |
| 58 | Arcane Empower | 60 | A party buff | So the last levels before 60 are not empty |

24 unlocks. Longest wait between two of them: 4 levels. With the class's weapon and armour rungs counted in: 3 levels.

### Mystic

| Level | Spell | Today | What it does | Arrives now because |
|---|---|---|---|---|
| 1 | Frost Strike | 1 | An ice hit on one monster | The Ratwarren: the first fights |
| 2 | Dewfall | 4 | Heals yourself | Heals come first for the healer |
| 5 | Mend Other | 16 | Heals a friend | Sproutling Glade at 5 is where new players first hunt side by side; the healer can heal from there, not from 16 |
| 7 | Mist Veil | 7 | Mana shield (Jay: level 7, cheap) | Unchanged |
| 8 | Thorn Strike | 13 | An earth hit on one monster | A second element by 8: Elemental Clash |
| 11 | Sapdrain | 11 | An earth hit that heals you for part of its damage | Burrow Hills at 11: sturdy moles, long fights (unchanged) |
| 13 | Purify | 28 | Cures poison and the like | A level before Thornsnap Hollow (14), the Mystic's own ground: poison bites |
| 16 | Hailshards | 18 | Several ice shards at one monster | Thornsnaps shrug off earth altogether; the Mystic needs a second ice spell there |
| 17 | **Springtide** | none | NEW. A small heal for every party member within 3 steps | The first party caves (the Rootcellar under the Hollow, the Molework): the party heal that left with the sword skills |
| 21 | **Frost Wave** | 21 | A cone of ice in front of you that slows | Smugglers' Ridge at 19: bandits come in twos and threes; slow them and step back |
| 23 | Rimebind | 38 | An ice hit that pins the monster | The Old Quarry at 23: pin the sentinel and deal with the archers |
| 25 | Bramble Patch | 26 | Thorny ground for a few seconds | The Quarry: slow sentinels walk through it |
| 28 | Conjure Healing Rune | 24 | Makes a rune | Before the Watchtower and the boss: runes for the party |
| 31 | Bloomburst | 30 | Heals a friend and hurts the monsters around them | The Watchtower: heal the tank and hurt what stands on them |
| 32 | Barkskin | 32 | The party takes less damage for a while | Unchanged |
| 34 | Vinewall | 34 | Grows a wall of vines | Unchanged |
| 36 | **Mass Mend** | 36 | A strong heal for every party member within 4 steps | Unchanged: the big party heal |
| 39 | Tidecrash | 45 | A wave that throws monsters back | Hornpath Ridge at 40: grazers charge; throw them back |
| 43 | Rejuvenate | 42 | A heal that keeps working for a while | A level before Blighthive Gully (44), the Mystic's own Floor 2 ground: long, wearing fights against poison |
| 46 | Conjure Binding Rune | 48 | Makes a rune | Fills the gap |
| 48 | Summon Wolf Companion | 50 | A summoned helper | Dustwind Steppe: something else for the Cutthroats to hit |
| 52 | Hailshards learns Spike | none | UPGRADE, no new button. The last shard is a great spike of ice: one heavy hit | Bullrun Canyon at 52: Stonehide Bulls |
| 54 | **Thornfield** | 55 | A big ring of thorns around you | The Canyon's herds |
| 57 | Linked Mend | 60 | A heal that jumps from friend to friend | Parties in Bullrun Canyon, and so the last levels are not empty |

24 unlocks. Longest wait between two of them: 4 levels. With the class's weapon and armour rungs counted in: 3 levels.

### The four clocks side by side

| Level | Vanguard | Ranger | Arcanist | Mystic |
|---|---|---|---|---|
| 1 | Heavy Strike | Piercing Shot | Ember Strike | Frost Strike |
| 2 |  |  |  | Dewfall |
| 3 | Second Wind |  |  |  |
| 4 |  | Field Dressing | Mending Spark |  |
| 5 | Shield Bash |  |  | Mend Other |
| 6 |  |  | **Cinder Burst** |  |
| 7 |  | Double Nock | Mana Ward | Mist Veil |
| 8 |  |  |  | Thorn Strike |
| 9 | Rending Blow |  | Volt Strike |  |
| 11 |  | Recoil Shot |  | Sapdrain |
| 12 | **Crescent Cut** |  | Forked Arc |  |
| 13 |  | Keen Sight |  | Purify |
| 14 |  | Snare | **Fireburst Wave** |  |
| 15 | Rally Cry |  |  |  |
| 16 |  | **Scatter Shot** |  | Hailshards |
| 17 |  |  | Ember Barrage | **Springtide** |
| 18 | **Whirlwind** | Piercing Shot learns Ambush |  |  |
| 21 | Iron Reach |  | Repulse | **Frost Wave** |
| 22 |  | Tracker's Mark | **Arc Beam** |  |
| 23 | Charge |  |  | Rimebind |
| 24 |  | **Ricochet** | Emberfield |  |
| 25 |  | Disengage |  | Bramble Patch |
| 26 | Bloodoath Strike |  | Gale Step |  |
| 27 |  | Caltrops | Conjure Fire Rune |  |
| 28 |  |  |  | Conjure Healing Rune |
| 29 | Iron Hide |  | Blink |  |
| 30 |  | **Radiant Shot** |  |  |
| 31 |  |  | Ember Strike learns Brand | Bloomburst |
| 32 | **Earthsplitter** | Swift Foot |  | Barkskin |
| 34 | Intimidate | Breach Arrow | Conjure Barrier Rune | Vinewall |
| 36 |  | Mercy Shot |  | **Mass Mend** |
| 37 |  |  | Gravity Well |  |
| 38 | Sunder |  |  |  |
| 39 |  |  |  | Tidecrash |
| 40 |  |  | Tailwind |  |
| 41 | Counterguard | Camouflage |  |  |
| 43 |  |  | Conjure Strike Rune | Rejuvenate |
| 44 |  | **Sunburst Volley** |  |  |
| 45 | **Tremor Stomp** |  |  |  |
| 46 |  |  | Summon Ember Sprite | Conjure Binding Rune |
| 47 |  | **Lance Shot** |  |  |
| 48 |  |  |  | Summon Wolf Companion |
| 49 | Battle Hymn |  | Static Field |  |
| 52 |  | Recoil Shot learns Hobble | **Ember Barrage learns Comet** | Hailshards learns Spike |
| 53 | Heavy Strike learns Hew |  |  |  |
| 54 |  |  |  | **Thornfield** |
| 55 |  | Eagle Eye | **Stormcall** |  |
| 56 | Standard of Defiance |  |  |  |
| 57 |  |  |  | Linked Mend |
| 58 |  | Rapid Volley | Arcane Empower |  |
| 60 | Guardian Stance |  |  |  |

- **Big moments never share a level** between classes, and none falls on level 10 (Captain Dorrow's weapon), 19 (the quest armour) or 20 (promotion and the rare named weapon), so those stay moments of their own.
- **Small unlocks do share levels.** Ninety unlocks do not fit on sixty levels without it. What differs is what arrives: at level 5 the Vanguard learns Shield Bash and the Mystic learns to heal a friend.
- **The rhythms differ,** as `docs/design/spells.md` set out: the Arcanist is front-loaded (an area spell at 6, three attacks by 9); the Mystic gets its heals first (2 and 5) and its second attack last (8); the Ranger gets its distance tools early (knock-back 11, pin 14); the Vanguard's hit-many comes late and stays weak (12, 18).
- **No class waits more than 3 levels** for something new once its weapon and armour rungs (`tools/gen_gear.py`) are counted in; never more than 5 for a spell alone. Weapon tiers at the smith come on top, whenever the shards are there.

## 4. Sleepers (NOT FOR PLAYERS: never copy this table into the wiki, the website, NPC talk, the Journal, the Arbiter's or Vesper's notes, or the testers)

**Status, 2026-12-22: UNPROVEN. The table below is a guess that the first measurements did not bear out; nothing a player reads mentions it, and no sleeper counts as real until it is measured.** Four pairs were measured twice (`docs/playtests/measure/sp2_sleepers_a.md` and `_b.md`; equipped real-player copies, 15 minutes a cell, each ground hunted from its gate, experience an hour, older ground against newer):

| Sleeper | Older ground | Newer ground | Older against newer | Verdict |
|---|---|---|---|---|
| Ranger 25, Ricochet | Wolf Copse 127,740 and 137,669 | The Old Quarry 115,184 and 118,015 | +11% and +17% | roughly works (aim +15 to +30%) |
| Vanguard 19, Whirlwind | Waspgrass Fields 75,046 and 84,417 | The Bandit Road 98,994 and 104,243 | -24% and -19% | not judged: the tester cast Whirlwind 2 or 3 times a cell (short of mana) |
| Mystic 22, Frost Wave | Wolf Copse 92,491 (the 50,681 run is spoiled: the tester stopped drinking its potions) | Smugglers' Ridge 120,826 and 117,888 | -22% | fails |
| Arcanist 7, Cinder Burst | The Ratwarren 31,688 and 29,499 | Sproutling Glade 64,583 and 65,978 | -51% and -55% | fails |

The lead's rule from here (2026-12-22): measure first, then place. A sleeper goes only on a pair that a measured grid (every class on every ground at each unlock level) shows is already within about 10%, so one spell can tip it; where no such pair exists the sleeper moves to the nearest unlock that has one, or its edge becomes something other than experience an hour (proposed, not built). Twelve is the aim, not a quota. The eight sleepers not in the table above (levels 21 to 54) are unmeasured.

**The grid (ready, not yet run; `tools/ground_grid.py`).** `ground_grid.py plan` lays out the measurement and prints the one measure command: for each class, the levels from 6 to 30 at which it learns an attack, and at each the new ground (the class's own way up where two open together) with the nearest older grounds. Levels that bring a spell for many monsters come first, with two older grounds; other attacks' levels get one. As planned on 2026-12-22 it is 48 cells in 12 rounds of four testers, 10 minutes of hunting a cell, about three hours, no class and no ground twice in a round. `ground_grid.py read <label>` then writes the table: every older ground against the new one, read as close (within a tenth: one spell can tip it), already ahead, or too far behind, and a list of the close pairs. A pair is placed only when two runs agree. The plan measures the nearest older grounds, so two of the table's guesses below that reach far back (the Vanguard's at 18 and the Arcanist's at 6) are not in it; `--older` widens it at the cost of time. Floor 2's levels are not in this grid.

Twelve of the ninety unlocks, three per class, quietly make an older ground the better hunt for a few levels. The direction Jay agreed to said about one in three or four; this draft stops at about one in seven, because a pattern that regular stops being a secret. That is a departure from what he heard and is his or the lead's to overrule (judgement call 3).

| Class | Unlock | The new ground at that level | The older ground it wakes | Why | Window |
|---|---|---|---|---|---|
| Arcanist | Cinder Burst, 6 | Sproutling Glade | **The Ratwarren's deep Warren** (rats in clumps of 5 to 8) | one burst takes a whole clump | 6 to 8 |
| Vanguard | Whirlwind, 18 | The Bandit Road (19) | **Waspgrass Fields' Under-Hive** (clouds of 4 to 9) | a wasp has 45 health; one spin clears a cloud the Vanguard had to fight one by one | 18 to 21 |
| Vanguard | Iron Reach, 21 | The Old Quarry (23) | **Reedmarsh** (money) | snappers "carry more coins than their level suggests" and the water kept a Vanguard walking round; now it pulls them across | 21 to 24, gold not experience |
| Mystic | Frost Wave, 21 | Smugglers' Ridge | **Wolf Copse** (packs of 3 to 5) | a cone that slows the whole pack; wolves give more experience for their health than bandits | 21 to 24 |
| Ranger | Ricochet, 24 | The Old Quarry | **Wolf Copse and the Bramble Run** (packs) | one arrow, three or four wolves; the Mystic has just left | 24 to 27 |
| Arcanist | Emberfield, 24 | The Old Quarry | **Thornsnap Hollow** | thornsnaps are rooted, so they cannot leave burning ground, and they are weak to fire | 24 to 27 |
| Mystic | Bramble Patch, 25 | The Old Quarry | **Shard Fields** | shardlings are weak to earth and stand in pairs: one patch, both | 25 to 28 |
| Ranger | Radiant Shot, 30 | The Watchtower and the caves | **The Old Quarry and the Fallen Bastion** | holy skips the sentinels' physical resistance and hits their weakness: about a quarter more per shot | 30 to 34 |
| Ranger | Sunburst Volley, 44 | Dustwind Steppe (46), Cutthroat Mesa (48) | **Strider Flats** (flocks) | the Ranger's first real area hit; the Flats were an Arcanist ground it walked past | 44 to 48 |
| Arcanist | Static Field, 49 | Bullrun Canyon (52) | **Blighthive Gully** (hives) | Blight Wasps shoot from four steps and hold their place round the hive, so they stand in the field | 49 to 52 |
| Vanguard | Hew, 53 | Bullrun Canyon | **Hornpath Ridge's Herd Bulls** | a Herd Bull gives the most experience for its health on Floor 2; the finish makes running the loops for bulls worth it | 53 to 56 |
| Mystic | Thornfield, 54 | Cutthroat Mesa, the Canyon | **Strider Flats and the Steppe's flocks** | the Mystic's first ring; ten levels after the Ranger was there | 54 to 58 |

**How big:** the aim is 15 to 30% more experience (or gold) an hour than the new ground, for that class, for 3 to 5 levels. It fades by itself: the old ground's monsters give the same experience while each level costs more. A player who finds all three of their class's sleepers gains about 4% over the sixty levels; that is the only place leveling speed is meant to move.

**Every size above is an estimate.** None is measured. Part 2 measures each one (section 9) and tunes it with the spell's own numbers, never with the ground.

**Three sleepers lean on a weakness that exists today** (fire on thornsnaps, earth on shardlings, holy on the ruin guards). Floor 2's monsters have none; no new weaknesses are added for this.

**Keeping it quiet**
- Spell descriptions say what a spell does, never where it is good.
- The Journal's Next line, `!upgrade`, signposts, ground notes and NPCs go on naming grounds by posted level only. None of them reads this table, and part 2 adds a check that no player-facing text names a sleeper's spell and ground together.
- **The wiki** prints each monster's weaknesses on its own page today ("Elements: fire -15% (weak)"). That stays, as in Tibia, and is how a sharp player works it out. The wiki generator must not grow a "best hunted with" or "good grounds for this spell" line, and spell pages must not list monsters.
- The Arbiter and Vesper answer from the game's public data; this file is not in what they read and must stay out.
- The "why it arrives" lines in section 3 are the intended use only. For a sleeper, that line gives the cover story on purpose.

## 5. The pull to keep playing

**5.1 The calendar.** Per class, spells and gear rungs merged: something new at least every third level from 1 to 60, a big moment about every ten levels, and the big moments spread so two never land together (section 3).

**5.2 The unlock moment** (today: one line of text, "You learned ...").
- The spell's own effect plays on the character, with the level-up sound.
- A line in the middle of the screen names it: "New spell: Crescent Cut", and for an upgrade "Heavy Strike has learned Hew".
- It is in the spell list and on the action bar at once, ready to cast.
- A big moment gets one more beat: the effect at its rank 3 size, once.

**5.3 The next thing in sight.** The spell list always shows the next unlock as a locked entry: its name, its level and its icon greyed, nothing else. One entry only, so there is always a next thing and never a whole list to read ahead.

**5.4 Ranks, for signature spells only.** Three spells per class gain rank 2 and rank 3 by being cast:

| Class | Signature spells |
|---|---|
| Vanguard | Heavy Strike, Whirlwind, Earthsplitter |
| Ranger | Piercing Shot, Scatter Shot, Ricochet |
| Arcanist | Ember Strike, Fireburst Wave, Arc Beam |
| Mystic | Frost Strike, Frost Wave, Mend Other |

- Rank 2 after 400 casts: 5% stronger and a visibly grander effect. Rank 3 after 2,500 casts: 10% stronger and grander again. At the testers' pace that is about 3 and 18 hours of hunting with the spell.
- The spell list shows the count ("Rank 2: 212 of 400 casts").
- The looks use the "spell looks bigger" mechanism the game already has (`evolve`), switched from level to rank for these twelve.
- Everything else stays one rank, so the bar does not bloat and there is no pressure to grind every spell.
- Inside the balance: for fighters, spells are 7 to 23% of their damage, so rank 3 adds at most 2%. For casters it adds up to 8%, and it is counted inside the casters' step (section 6).

**5.5 A bar a hand can use.** Four would-be spells are upgrades to a spell already held, and three old spells fold away:

| Class | Attack buttons at level 60 | Folded or retired |
|---|---|---|
| Vanguard | 7: Heavy Strike, Rending Blow, Bloodoath Strike, Sunder, Crescent Cut, Whirlwind, Earthsplitter (control beside them: Shield Bash, Charge, Tremor Stomp) | version 1's Hewing Blow became Heavy Strike's Hew |
| Ranger | 8: Piercing Shot, Rapid Volley, Mercy Shot, Radiant Shot, Scatter Shot, Ricochet, Sunburst Volley, Lance Shot (control: Recoil Shot, Snare) | Ambush Shot folds into Piercing Shot at 18; Double Nock becomes Rapid Volley at 58; version 1's Hobbling Shot became Recoil Shot's Hobble |
| Arcanist | 8: Ember Strike, Volt Strike, Ember Barrage, Cinder Burst, Forked Arc, Fireburst Wave, Arc Beam, Stormcall (ground: Emberfield, Static Field) | Searing Brand folds into Ember Strike at 31; version 1's Ember Comet became Ember Barrage's last bolt |
| Mystic | 7: Frost Strike, Thorn Strike, Sapdrain, Hailshards, Frost Wave, Tidecrash, Thornfield (ground: Bramble Patch; control: Rimebind) | version 1's Glacial Spike became Hailshards' last shard |

So seven spells are new (Crescent Cut, Earthsplitter, Tremor Stomp, Lance Shot, Cinder Burst, Static Field, Springtide), four are upgrades, and every one has a shape or a job no other spell of its class has. No screen-filling effects below level 55: the largest new shape is a line.

**5.6 Looks.** Each spell's effect, and what has to be drawn:

| Spell | Effect | Status |
|---|---|---|
| Crescent Cut | steel arc | ours, one of the 18 due to be redrawn by hand |
| Earthsplitter, Tremor Stomp | ground crack | ours, due to be redrawn |
| Hew | a red finishing flash on Heavy Strike's steel arc | **new effect needed** |
| Lance Shot | a long bright arrow | **new missile needed**; until then the sniper arrow |
| Hobble | stun stars on Recoil Shot | have |
| Cinder Burst | fire bolt, fire area | have |
| Static Field | crackling ground | **new effect needed**; until then the energy area with our violet bolt |
| Comet | meteor | ours, due to be redrawn |
| Springtide | a ring of spring water | **new effect needed**; until then green rings with our bloom |
| Spike | ice spires | ours, due to be redrawn |
| Brand (on Ember Strike) | the fire that keeps burning | have |

Spells from level 1 to 60 that depend on our own 18 effects (all due to be redrawn by hand, so these change look when that is done): Heavy Strike, Whirlwind, Crescent Cut (steel arc); Earthsplitter, Tremor Stomp (ground crack); Standard of Defiance (war banner); Ember Strike, Emberfield (ember pillar); Volt Strike, Stormcall, Static Field (violet bolt); Gravity Well (void pull); Comet (meteor); Frost Strike, Spike (ice spires); Mist Veil (leaf ward); Thorn Strike, Bramble Patch, Vinewall, Thornfield (thorn burst); Bloomburst, Springtide (bloom).

**Art needs in all (listed, not made):** 7 spell icons; 4 new effects (Hew's finish, the lance arrow, static ground, the spring ring); rank 2 and rank 3 looks for the 12 signature spells (24 larger or richer versions, best drawn with the 18); a locked-spell frame for the spell list.

## 6. The casters: damage and staying alive

**The damage step, re-derived.** Two measurements now:
- The controlled test (`docs/playtests/measure/after.json`, same ground, no town trips): casters deal 55 to 75% of the fighters' damage at levels 15 and 22, level with them at 10.
- NR16's fair hours (`docs/playtests/night/2026-12-21-nr16.md`): experience an hour while hunting at level 20 was Vanguard 95k, Ranger 75k, Arcanist 41k, Mystic 18k; at 28 it was 100k, 87k, 17k and 58k.

NR16's gap is much wider than the damage gap, and the report says why: town trips for potions, deaths with no health potion left, and heals that were weighed thousands of times and cast under ten times an hour because the mana shield had taken the mana. More damage would not fix that. So:

- **The step stays x1.30** (nothing up to level 10, rising to x1.30 at 22, held), in the fold table beside the fighters'. With rank 3 on a caster's signature spells it comes to about x1.38, against the x1.5 that full parity on one monster would take. Casters stay a little behind on one monster and ahead on many, which is Jay's own description of them.
- It costs no mana, so about a fifth fewer mana potions per kill (Jay, Q154: the burn must not be "ridiculous"; NR16's casters paid 1,400 to 1,900 gold in potions per trip against 500 to 1,400 earned).

**Staying alive** (what in this design answers NR16):
1. **Fewer hits arrive.** Each caster gets a way to keep monsters off much earlier, at the ground where the testers died: the Arcanist's Repulse at 21 (was 38) for the Bandit Road, the Mystic's Rimebind at 23 (was 38) for the Quarry's sentinels, Emberfield at 24 (was 32) and Bramble Patch at 25 for slow monsters to walk through.
2. **The shield gets cheaper with use.** Mana Ward and Mist Veil gain ranks like the signature spells: at rank 2 each point of damage costs 0.9 mana, at rank 3 0.8. Jay's rule (level 7, cheap to switch on) is untouched; this is the shield he called "the core mechanic" becoming better at its job.
3. **The shield says when it is failing.** At a quarter mana the ward flickers and sounds, so the player drinks or steps back before the health bar is all that is left.
4. **Shorter fights** from the step itself.

Not proposed: changing how much of a hit the shield takes, or potion prices. Both are Jay's own decisions.

## 7. The other aims from version 1

- **The Vanguard's area attack:** Crescent Cut at 12 and Whirlwind at 18 (33 today). Whirlwind keeps its weak numbers ("deliberately weak": the Vanguard stays the hardest class alone).
- **The Mystic's party heal:** Springtide at 17 (60% of Mass Mend, 3 steps), in time for the first party caves; Mass Mend stays at 36. Mend Other comes down from 16 to 5.
- **Levels 45 to 60:** four or five unlocks per class and never more than 4 levels apart; today there is one every five levels, and only two of the sixteen are attacks.
- **Names:** all original; `check_names.py` passes on this document.
- **Leveling pace per floor:** unchanged except inside a sleeper's window (section 4) and for the casters, who come up to the fighters' pace and not past it.

## 8. The new spells' and upgrades' numbers

Written as `spells.lua` writes damage (a share of weapon skill for fighters, of magic level for casters; a class's first attack is 0.8 to 1.5 for fighters, 1.2 to 2.0 for casters).

| Spell | Class, level | Strength | Shape and extras | Mana | Cooldown |
|---|---|---|---|---|---|
| Crescent Cut | Vanguard 12 | 0.6 to 1.0, physical | three squares in front | 30 | 6 s |
| Earthsplitter | Vanguard 32 | 0.7 to 1.1, physical | line of five ahead | 70 | 10 s |
| Tremor Stomp | Vanguard 45 | 0.5 to 0.8, physical | the squares next to you, pins 1 s | 80 | 14 s |
| Hew | Vanguard 53 | Heavy Strike x1.33 | only on a monster below a third health | as Heavy Strike | as Heavy Strike |
| Lance Shot | Ranger 47 | 0.8 to 1.3, physical | line of seven ahead | 80 | 8 s |
| Ambush | Ranger 18 | Piercing Shot with Ambush Shot's bonus | only on an untouched monster | as Piercing Shot | as Piercing Shot |
| Hobble | Ranger 52 | no extra damage | Recoil Shot also slows 40% for 4 s | as Recoil Shot | as Recoil Shot |
| Cinder Burst | Arcanist 6 | 0.7 to 1.2, fire | target and the squares next to it | 35 | 6 s |
| Brand | Arcanist 31 | Searing Brand's burn | on Ember Strike, once every 8 s | as Ember Strike | as Ember Strike |
| Static Field | Arcanist 49 | 0.4 to 0.7 a second, energy | three by three for 6 s | 160 | 16 s |
| Comet | Arcanist 52 | last bolt 2.0 to 3.0, fire | Ember Barrage's cooldown rises to 10 s | 140 | 10 s |
| Springtide | Mystic 17 | heals 0.6 to 1.0 | party within 3 steps | 90 | 4 s |
| Spike | Mystic 52 | last shard 1.8 to 2.8, ice | Hailshards' cooldown rises to 10 s | 130 | 10 s |

Every attack shares the 2-second attack cooldown, so a new spell is a choice in that slot and never an extra hit on top. Moved spells keep today's numbers.

## 9. Proof plan (part 2)

`balance.py --check` cannot see spells: its model has one hunter for all classes. It passes today and will pass unchanged; the per-floor targets are not touched. The proof is `night.py measure`, extended:

1. **Each clock.** For each class and each ground on its path (section 2), a measured cell at the level the class arrives, before and after. Passes when: the Vanguard and Ranger are within 10% of today's kills an hour outside sleeper windows; the casters rise but do not pass the fighters' average; no class drinks clearly more mana; each new or moved spell is cast on the ground it was placed for (the damage meter already lists casts per spell).
2. **Each sleeper.** Two cells for that class at the middle of the window: the older ground against the new one. Passes when the older ground gives 15 to 30% more experience an hour (gold for the Reedmarsh one). A second pair two levels past the window must show the new ground ahead again. Below 15%: raise that spell's number. Above 30%: lower it. Twelve sleepers, 48 cells.
3. **Floor 2.** The measuring tool stops at level 22 today. It gets Floor 2's grounds so levels 35 to 60 are measured at all.
4. **Twice each.** Single cells swung by a third in the fold's measurement, and NR16's two level 20 hours differed by 4 deaths against 13. Every cell is run twice and only the pair is believed.
5. **The casters' survival:** NR16's level 20 and 28 band hours again, twice. Passes when caster deaths on solo routes fall, heals are cast, and potion gold per trip is below what the hunt paid.
6. `balance.py --check` gains the checks: the casters' step in the fold table, rank bonuses inside their limits, the sleepers' measured sizes read from the result files.

**What the testers learn, and do not.**
- They learn the kit as a player does: each new spell's shape and when it pays (a cone when two or more stand in it, the pin on a monster that runs, the pull on one that shoots), from the spell's own description. Coverage lines: every class's tester casts every spell of its level at least once in a band run.
- They choose grounds as today: the Journal's Next line, posted levels, and leaving after two deaths or a stall. **They are never given the sleepers table.** A tester may come to prefer an older ground only from its own results there, as a sharp player would.
- The measuring tool is told which ground to stand on. That is us measuring, not the testers knowing; the two stay separate in the code and the selftest checks that the testers' rules name no sleeper ground.

## 10. Judgement calls (Claude's call, Jay can veto any)

1. Each class's ground path in section 2 where the plan names no class for a ground.
2. Every unlock level in section 3.
3. Twelve sleepers (three per class) and not the one in three or four asked for.
4. Which grounds wake up, and that three of them use Wolf Copse and three the strider flocks, at different levels.
5. The sleepers' size (15 to 30%) and window (3 to 5 levels).
6. No new monster weaknesses.
7. Ranks for three signature spells per class and the two shields only; 400 and 2,500 casts; 5% and 10%.
8. The shield costing 0.9 and 0.8 mana per point of damage at ranks 2 and 3, and its warning at a quarter mana.
9. The casters' step staying at x1.30 and short of parity.
10. Folding Ambush Shot, Searing Brand and Double Nock into other spells: three spells in the game today stop being buttons of their own.
11. Mend Other at level 5 and Springtide at 17.
12. Whirlwind at 18 with its weak numbers.
13. Showing one locked next spell, not the whole ladder.
14. All numbers in section 8.

## 11. What part 2 would touch (for the lead)

- `lib/spirebound/spells.lua` (levels, seven new rows, four upgrades, three folds, one new shape), `scripts/spirebound/spells.lua` (the unlock moment, ranks, the ward's rank and warning), the fold table in `tools/balance.py`.
- The client: the spell list's locked entry and rank counts, the unlock banner (`tools/gen_spellbook.py`, `game_spirebound`).
- `DESIGN.md` 5.3b and `docs/design/spells.md`, the wiki and website, the Portuguese and Spanish lines, the tutorial's "Level 4! You have learned your first healing spell" (the heal levels move).
- Tests through the real cast path; tester rules, coverage, `night.py selftest`; the boot test; the measurements in section 9.
- A check that no player-facing text gives a sleeper away.

## Appendix A. Version 1's ladder (superseded; kept for the record)

Version 1 gave every class a second attack at level 6, moved seven spells, added eleven and proposed the same x1.30 step. Its tables:


Each table lists the class's own spells in the new order, with today's level beside the new one. An empty last column means the spell is unchanged. The six shared utilities (Kindle, Wayfinder, Cleanse, Skystep, Hearth Ration, Quickstep, levels 8 to 16) and the style abilities (earned through the style tree, not by level) are unchanged and left out.

#### Vanguard

| Level today | New level | Spell | What it does | Mana | Why it changes |
|---|---|---|---|---|---|
| 1 | 1 | Heavy Strike | A hard blow on the monster you are fighting | 20 |  |
| 4 | 4 | Second Wind | Heals yourself | 30 |  |
| 12 | **6** | Shield Bash | A blow that knocks the monster back one step and pins it for 2 seconds | 25 | A second attack by level 8 |
| 16 | **11** | Rending Blow | A cut that leaves the monster bleeding for a few seconds | 35 | Something new every five levels |
| none | **15** | **Crescent Cut** (new) | A wide cut that hits the three squares in front of you | 30 | The first hit on more than one monster; brings back the frontal cut that left with the sword skills |
| 33 | **19** | Whirlwind | A spin that hits everything next to you (weak on purpose) | 60 | The area attack near level 20, numbers unchanged |
| 20 | 20 | Rally Cry | Every monster within 3 steps turns on you | 40 |  |
| 22 | 22 | Iron Reach | Pulls a monster up to 5 steps away to your side | 50 |  |
| 25 | 25 | Charge | A 3-step rush that ends in a ground shake | 70 |  |
| 28 | 28 | Bloodoath Strike | A blow that heals you for 40% of its damage | 45 |  |
| 30 | 30 | Iron Hide | You take 30% less damage for 6 seconds | 80 |  |
| none | **33** | **Earthsplitter** (new) | A crack that runs five squares ahead and hits everything on it | 70 | Takes Whirlwind's old place; a line to aim, not a stronger spin |
| 36 | 36 | Counterguard | Sends part of each physical blow back at the monster | 70 |  |
| 40 | 40 | Intimidate | Slows every monster within 2 steps | 90 |  |
| 45 | 45 | Sunder | A blow that breaks armour: the monster takes more damage for a while | 60 |  |
| none | **48** | **Tremor Stomp** (new) | A stomp that hits everything next to you and pins it for 1 second | 80 | Fills 45 to 60; gives the tank a way to hold a pack still |
| 50 | 50 | Battle Hymn | A party buff | 150 |  |
| 55 | 55 | Standard of Defiance | Plants a banner that strengthens the party around it | 110 |  |
| none | **57** | **Hewing Blow** (new) | A blow that hits harder the more wounded the monster is | 70 | Fills 45 to 60; a finishing hit for long fights |
| 60 | 60 | Guardian Stance | Players next to you take less damage | 120 |  |

Longest wait between two spells of its own: 8 levels today, 5 with this ladder.

#### Ranger

| Level today | New level | Spell | What it does | Mana | Why it changes |
|---|---|---|---|---|---|
| 1 | 1 | Piercing Shot | A hard shot at the monster you are fighting | 20 |  |
| 4 | 4 | Field Dressing | Heals yourself or a friend | 40 |  |
| 12 | **6** | Double Nock | Two quick arrows at one monster | 25 | A second attack by level 8 |
| 18 | **11** | Recoil Shot | A shot that knocks the monster back | 40 | Something new every five levels; the first tool to keep distance |
| 13 | 13 | Keen Sight | Shows hidden creatures within 6 steps | 40 |  |
| 16 | 16 | Scatter Shot | A cone of arrows in front of you | 45 |  |
| 20 | 20 | Snare | Pins a monster in place | 60 |  |
| 22 | 22 | Ambush Shot | Hits harder on a monster that has not been touched yet | 40 |  |
| 24 | 24 | Disengage | A leap backwards | 60 |  |
| 28 | 28 | Tracker's Mark | The marked monster takes more damage | 60 |  |
| 30 | 30 | Caltrops | A patch of ground that slows what walks on it | 60 |  |
| 32 | 32 | Swift Foot | A stronger haste | 100 |  |
| 34 | 34 | Breach Arrow | Opens a blocked way | 50 |  |
| 35 | 35 | Ricochet | An arrow that jumps on to nearby monsters | 60 |  |
| 38 | 38 | Radiant Shot | A shot of holy damage | 70 |  |
| 42 | 42 | Mercy Shot | Hits harder on a wounded monster | 60 |  |
| 45 | 45 | Sunburst Volley | Holy arrows on the target and everything next to it | 110 |  |
| none | **48** | **Lance Shot** (new) | An arrow that flies through every monster in a line of seven squares | 80 | Fills 45 to 60; the line shot that left with the sword skills |
| 50 | 50 | Camouflage | Invisible for a while | 120 |  |
| none | **53** | **Hobbling Shot** (new) | A shot that slows the monster by 40% for 4 seconds | 60 | Fills 45 to 60; one more tool to keep distance |
| 55 | 55 | Eagle Eye | A party buff | 180 |  |
| 60 | 60 | Rapid Volley | Several fast arrows at one monster | 110 |  |

Longest wait between two spells of its own: 8 levels today, 5 with this ladder.

#### Arcanist

| Level today | New level | Spell | What it does | Mana | Why it changes |
|---|---|---|---|---|---|
| 1 | 1 | Ember Strike | A fire hit on one monster | 20 |  |
| 4 | 4 | Mending Spark | Heals yourself | 25 |  |
| 12 | **6** | Volt Strike | An energy hit on one monster | 20 | A second attack by level 8, and a second element |
| 7 | 7 | Mana Ward | Mana shield: damage is taken from mana (Jay, level 7, cheap) | 20 |  |
| none | **12** | **Cinder Burst** (new) | A small fire blast on the target and the squares next to it | 45 | Takes Volt Strike's old place; the first area spell, six levels sooner than today |
| 16 | 16 | Forked Arc | Lightning that jumps on to nearby monsters | 45 |  |
| 18 | 18 | Fireburst Wave | A cone of fire in front of you | 80 |  |
| 20 | 20 | Ember Barrage | Several fire bolts at one monster | 50 |  |
| 23 | 23 | Arc Beam | A line of lightning ahead of you | 110 |  |
| 26 | 26 | Gale Step | A stronger haste | 100 |  |
| 27 | 27 | Conjure Fire Rune | Makes a rune | 300 |  |
| 30 | 30 | Blink | A short teleport | 80 |  |
| 32 | 32 | Emberfield | Burning ground for a few seconds | 120 |  |
| 34 | 34 | Conjure Barrier Rune | Makes a rune | 500 |  |
| 35 | 35 | Searing Brand | A fire hit that keeps burning | 60 |  |
| 38 | 38 | Repulse | A ring of energy that throws monsters back | 90 |  |
| 40 | 40 | Tailwind | Haste for the party | 150 |  |
| 42 | 42 | Gravity Well | Drags monsters together | 120 |  |
| 45 | 45 | Conjure Strike Rune | Makes a rune | 600 |  |
| none | **48** | **Ember Comet** (new) | One heavy fire hit on a single monster | 140 | Fills 45 to 60; the first big single hit (today that waits for level 100) |
| 50 | 50 | Summon Ember Sprite | A summoned helper | 300 |  |
| none | **53** | **Static Field** (new) | Crackling ground, three by three, for 6 seconds | 160 | Fills 45 to 60; Emberfield's energy twin, so both elements have ground to fight on |
| 55 | 55 | Stormcall | A big ring of lightning around you | 300 |  |
| 60 | 60 | Arcane Empower | A party buff | 220 |  |

Longest wait between two spells of its own: 5 levels today, 5 with this ladder.

#### Mystic

| Level today | New level | Spell | What it does | Mana | Why it changes |
|---|---|---|---|---|---|
| 1 | 1 | Frost Strike | An ice hit on one monster | 20 |  |
| 4 | 4 | Dewfall | Heals yourself | 25 |  |
| 13 | **6** | Thorn Strike | An earth hit on one monster | 20 | A second attack by level 8, and a second element |
| 7 | 7 | Mist Veil | Mana shield: damage is taken from mana (Jay, level 7, cheap) | 20 |  |
| 11 | 11 | Sapdrain | An earth hit that heals you for part of its damage | 25 |  |
| 16 | 16 | Mend Other | Heals a friend | 70 |  |
| 18 | 18 | Hailshards | Several ice shards at one monster | 45 |  |
| none | **20** | **Springtide** (new) | A small heal for every party member within 3 steps | 90 | The party heal near level 20; Mass Mend stays the big one at 36 |
| 21 | 21 | Frost Wave | A cone of ice in front of you that slows | 70 |  |
| 24 | 24 | Conjure Healing Rune | Makes a rune | 400 |  |
| 26 | 26 | Bramble Patch | Thorny ground for a few seconds | 100 |  |
| 28 | 28 | Purify | Cures the party of poison and the like | 90 |  |
| 30 | 30 | Bloomburst | Heals a friend and hurts the monsters around them | 90 |  |
| 32 | 32 | Barkskin | The party takes less damage for a while | 150 |  |
| 34 | 34 | Vinewall | Grows a wall of vines | 120 |  |
| 36 | 36 | Mass Mend | A strong heal for every party member within 4 steps | 160 |  |
| 38 | 38 | Rimebind | An ice hit that pins the monster | 80 |  |
| 42 | 42 | Rejuvenate | A heal that keeps working for a while | 100 |  |
| 45 | 45 | Tidecrash | A wave that throws monsters back | 110 |  |
| 48 | 48 | Conjure Binding Rune | Makes a rune | 500 |  |
| 50 | 50 | Summon Wolf Companion | A summoned helper | 300 |  |
| none | **52** | **Glacial Spike** (new) | One heavy ice hit on a single monster | 130 | Fills 45 to 60; the Mystic has no heavy single hit today |
| 55 | 55 | Thornfield | A big ring of thorns around you | 300 |  |
| 60 | 60 | Linked Mend | A heal that jumps from friend to friend | 140 |  |

Longest wait between two spells of its own: 5 levels today, 5 with this ladder.

#### Version 1's new spells

Damage is written the way `spells.lua` writes it (a share of the weapon skill for fighters, of magic level for casters). For comparison, each class's first attack is 0.8 to 1.5 (fighters) or 1.2 to 2.0 (casters).

| Spell | Class, level | Damage | Shape and extras | Mana | Cooldown | Effect reused |
|---|---|---|---|---|---|---|
| Crescent Cut | Vanguard 15 | 0.6 to 1.0, physical | three squares in front | 30 | 6 s | steel arc (ours) |
| Earthsplitter | Vanguard 33 | 0.7 to 1.1, physical | line of five ahead | 70 | 10 s | ground crack (ours) |
| Tremor Stomp | Vanguard 48 | 0.5 to 0.8, physical | the squares next to you, pins 1 s | 80 | 14 s | ground shake, ground crack |
| Hewing Blow | Vanguard 57 | 1.0 to 1.6, physical | one monster, more on a wounded one | 70 | 10 s | red hit, blood |
| Lance Shot | Ranger 48 | 0.8 to 1.3, physical | line of seven ahead | 80 | 8 s | arrow, hit |
| Hobbling Shot | Ranger 53 | 0.8 to 1.3, physical | one monster, slows 40% for 4 s | 60 | 10 s | arrow, stun stars |
| Cinder Burst | Arcanist 12 | 0.9 to 1.5, fire | target and the squares next to it | 45 | 6 s | fire bolt, fire area |
| Ember Comet | Arcanist 48 | 2.0 to 3.0, fire | one monster | 140 | 12 s | meteor (ours) |
| Static Field | Arcanist 53 | 0.4 to 0.7 a second, energy | three by three for 6 s | 160 | 16 s | energy area, violet bolt (ours) |
| Springtide | Mystic 20 | heals 0.6 to 1.0 (Mass Mend: 1.0 to 1.6) | party within 3 steps | 90 | 4 s | green rings, bloom (ours) |
| Glacial Spike | Mystic 52 | 1.8 to 2.8, ice | one monster | 130 | 12 s | ice spires (ours) |

