# Floor 3, Rootwell Fogwood: monsters, bosses and numbers (design, 2026-12-23)

Status: design only, nothing built. Roadmap FX1. Everything here is **Claude's call and Jay can veto any line**, unless it
quotes Jay. Jay, 2026-12-23: "mostly art work, so lets get to designing." The land, the town and the maps are in the
master file, `2026-12-23-floor3-design.md`; pets, quests, people and prices are the life session's.

No question here is open. On 2026-12-23 Jay said yes to every recommendation: Q175 (the Sleeping Trunk is a tree that wakes up), Q176
(how hard regrowth bites), Q177 (Fog Lurkers hide in marked patches of thick fog), Q178 (4 times the experience from level 61; live since
that day, 13:10) and Q188 (a raid is one party of eight, so the Trunk is sized for eight). Build step 1 is done; the lead hands out
the others.

## 0. The short version

- **The floor's idea:** the forest does not stay dead. Plants grow back unless you burn, freeze or cut them, and the fog
  has something in it.
- **Ten monsters** from today's roster keep their names and levels, and each gets one trick no lower floor has. Two new
  guards hold the labyrinth.
- **The best hunting is the Husk Hollows**, which needs three or four people, as Jay asked.
- **The two bosses teach the floor.** The Mossback Warden must be stripped of its moss. The Sleeping Trunk never moves: the
  party has to split up, cut its roots, and wake the friends it puts to sleep.
- **One problem, fixed first (section 6, build step 1):** from level 61 on, Floor 2 gave about 1.8 times as much experience an
  hour as Floor 3. Since 2026-12-23 Floor 3 gives 1.9 times as much as Floor 2 at level 75.

## 1. The rule of the floor: regrowth

**Which monsters regrow:** the Moss Crawler and the Rootbound Husk, 3% of their health every 4 seconds, as recorded in
`TWISTS` today. That number is not changed here. The Mossback Warden and the Sleeping Trunk have their own versions
(section 5). Bats, mantises, lurkers, wisps and the guards never regrow.

**The answer, in one sentence a player can learn:** *fire, frost, holy light or a bleeding cut stops a plant growing back
for 8 seconds.* This document calls that **scorched**. A scorched plant shows a wisp of black smoke instead of its green
shimmer, so everyone in the party can see it.

| Class | What scorches (level learned) | Alone at the ground's level |
|---|---|---|
| Vanguard | Rending Blow's bleed (9); a weapon with fire damage | the bleed lasts 10 s on a 6 s cooldown, so one plant stays scorched; a colony does not, which is why the Mire is not the Vanguard's ground |
| Ranger | Radiant Shot (30), Sunburst Volley (44) | one shot every 4 s keeps a plant scorched |
| Arcanist | every fire spell (Ember Strike from 1) | always scorching without trying; energy spells do not |
| Mystic | every ice spell (Frost Strike from 1, Frost Wave 21) | Frost Wave scorches a whole group, which suits the Mystic's Mire |

**What it costs a player who ignores it** (from the balance tool's damage model, 4 + level):

| Monster | Health | Regrows | Damage at the ground's level | Kill time, scorched | Kill time, not scorched |
|---|---|---|---|---|---|
| Moss Crawler, level 73 | 716 | 5.3 a second | 77 a second | 9.3 s | 10.0 s |
| Rootbound Husk, level 85 | 1,324 | 9.8 a second | 89 a second | 14.9 s | 16.7 s |

So on its own the trickle is mild: 7% to 12% longer. It bites when damage is spread over many plants, or when you walk
away: a nearly dead plant is whole again in about two minutes.

**Where it gets sharp: the Rootbound Husk goes to ground** (new, groups only). Once in its life, at a quarter of its
health, a husk stops fighting, sinks its roots and heals 6% a second (79) for up to 6 seconds, never above 60%. While it
does, it cannot move or hit, and it takes a quarter more damage.
- A party of three deals about 267 a second and finishes it in about two seconds.
- One level 85 player deals 89, which barely beats the healing. Scorched, it heals nothing and dies in about three.
- So the focus order writes itself: whoever calls "ground!" turns everyone onto that husk.

**Fairness rules for the builder:** a plant at full health never regrows (no hidden shield); regrowth stops for a plant
being hit by its own scorch; no camp monster regrows faster than one player of the ground's level can damage it, except a
husk gone to ground, which only stands in group grounds and the labyrinth.

**Not a copy of what exists.** Floor 1's Sproutling and Hedge Hexer, and Floor 4's planned Reed Witch, mend *others*: you
kill the healer. Here each plant mends *itself*, and the answer is which spell you use.

## 2. The roster

Health and hits are today's generated figures, except the mantis and the wisp, which hit softer (109 and 119 today; section 6.4). The levels are where each monster is met.

| Monster | Habit (weight) | Levels | Health | Biggest hit | Role in a fight |
|---|---|---|---|---|---|
| Spore Bat | swarm (0.5) | 62-82 | 623 | 79 | many weak ones, for area spells |
| Moss Crawler | colony (0.7) | 60-90 | 716 | 89 | wears you down |
| Fog Lurker | loner (1.6) | 64-90 | 810 | 99 | ambusher |
| Bark Mantis | pair (1.0) | 60-72 | 903 | 90 | duellist |
| Lantern Wisp | sentry (1.0) | 72-90 | 997 | 100 at range | shooter that will not be cornered |
| Rootbound Husk | pack (1.5) | 80-90 | 1,324 | 154 | front line of a pack |
| Moss Elder | loner (2.5) | 64-90 | 2,025 | 178 | leader, cuts off your retreat |
| Grove Hydraling | loner (3.0) | 85-90 | 3,505 | 214 | the apex hunt |
| Barkmask Keeper (new) | sentry (1.5) | 85-90 | 1,500 | 140 | labyrinth guard, front |
| Barkmask Piper (new) | sentry (1.1) | 80-90 | 1,000 | 110 at range | labyrinth guard and pack caster |

### What each one does that no Floor 1 or 2 monster does

| Monster | The trick | The answer |
|---|---|---|
| **Bark Mantis** | *Raises its blades:* every 8 s it freezes for a second, the two tiles in front turn red, then it strikes them for 1.6 times its hit. The first ordinary monster whose big hit is shown on the ground | step sideways; any knock back or pin cancels it |
| **Spore Bat** | *Bursts into spores:* where it dies a cloud stays for 4 s and poisons whoever stands in it. (Floor 1's shardlings flash once; this stays) | do not fight on one spot; pull the swarm along |
| **Moss Crawler** | *Regrows* | scorch it, finish one before starting the next |
| **Fog Lurker** | *Waits in the fog:* unseen until a climber is within 3 tiles, then strikes once for half again its hit. A puff of fog rises from its tile every 3 s, so careful eyes find it. Only in fog pockets, and only for the first strike | watch for puffs; Keen Sight shows it at 6 tiles; hit it from range first |
| **Lantern Wisp** | *Blinks:* when a climber comes next to it, it goes out and lights up again at another of its posts about 4 tiles off, at most once every 8 s | stay at range, or chase it once and hit it hard: it cannot blink again for 8 s |
| **Rootbound Husk** | *Goes to ground* (section 1) | everyone on it at once, scorched |
| **Moss Elder** | *Raises a wall:* three tiles of thorn vines behind its target for 5 s, never closing the last way out | fire burns vines, Breach Arrow breaks them, or fight where you stand |
| **Grove Hydraling** | *Two heads for one:* at two thirds and one third of its health a head falls. If it is not scorched within 5 s, two grow back and it hits 20% harder until it dies, twice at most | keep one scorching spell ready for each head |
| **Barkmask Keeper** | *Stands guard:* takes a third of the damage meant for a Piper within 2 tiles | pull the Keeper away with Rally Cry, or push the Piper out |
| **Barkmask Piper** | *The lure:* she plays, and after a one-second warning the furthest climber is walked 3 tiles toward her, out of the healer's reach. Every 12 s, never the same climber twice running | kill the Piper first; break her sight line round a corner |

**One change of habit to today's file:** the Spore Bat shoots from 4 tiles because the generator treats any "Bat" as a
shooter. A swarm that hangs back spoils area spells, so it should fly at the climber and bite (same damage).

### Looks: the closest Tibia creature and our own signature

Compare with these, build our own. The art session confirms the look numbers with `construct.py`, and every mount-sized or
boss look starts with three sketches for Jay.

| Monster | Compare with in Tibia | Obviously ours because |
|---|---|---|
| Bark Mantis | Insectoid Worker, Waspoid | bark plates with a pale crack down the back; blades held like folded branches |
| Spore Bat | Bat, Mutated Bat | round puffball body that glows amber from inside; leaves a thin spore trail |
| Moss Crawler | Crawler, Centipede | a carpet of bright moss with small white flowers, legs hardly showing |
| Fog Lurker | Killer Caiman, Crocodile | long, pale and eyeless, with a fan of feathery gills; its feet fade into mist |
| Lantern Wisp | Wisp | a small brass-coloured seed pod carried inside the flame |
| Rootbound Husk | Leaf Golem, Zombie | a hollow wooden body bound with red roots, green light through the ribs |
| Moss Elder | Haunted Treeling | stooped, with a beard of hanging moss and a bird's nest in its crown |
| Grove Hydraling | Hydra | bark hide; each head is a different flower bud, and a cut neck shows a glowing ring |
| Barkmask Keeper, Piper | Druid and Warrior outfits | carved masks of pale bark; he has a door-sized root shield, she a long bone pipe |
| Mossback Warden | Kongra, Behemoth | a giant long-armed ape whose back is a hillside garden, blooming with its coat |
| Sleeping Trunk | Haunted Treeling (it has no real match) | a tree stump as wide as a house with a sleeping face; one eye opens in each phase |

The Mossback Warden shares a word with Floor 1's Mossback Snapper, a turtle. It is an ape here so nobody mixes them up.

## 3. The eight grounds and the apex

This is the monster side of the shared table in the master file. Ids, titles, types and levels are those of
`maps/floor3_plan.py`. M mantis, B bat, L lurker, C crawler, W wisp, H husk, E elder, K keeper, P piper, Y hydraling; the
number is the group's size. "Lap" lists one loop's groups from the gate inward.

| Ground | Type | Levels | Lap, gate to deep | Far end or below | Heaviest moment (budget) |
|---|---|---|---|---|---|
| **Mantis Lea** | training | 60-66 | M1, M2, M2, C1, M2 | Moulting Hollow: M2 + M2 + C2 | 5.4 (16) |
| **Batroost Thicket** | class, Arcanist | 62-70 | B5, B6, B8, B7 | Roost Tree: B8 + B8 + B6 | 11 (22) |
| **Fogwood Run** | mixed | 64-72 | M2, L1, M1 + L1, M2, L1, E1 | Fog Cellar (party): L1 + M2; L1 + M2 + W1; K1 + P1 + M2; E1 + L1 + M2 | 6.1 (22) |
| **Lurkfog Tangle** | class, Vanguard | 66-75 | L1, L1, M2, L1, L1 | two L1 posts five tiles apart, then Hollowgrin | 3.2 (22) |
| **Mosswallow Mire** | class, Mystic | 68-78 | C2, C3, C3, C6, C9 | Rootmire: C3, C4, C5, C4, C6, nest C12; Old Quagback | 8.4 (22) |
| **Glowcap Dell** | mixed | 72-82 | B5, W2, B7, W1 + B3, B6, W3 | the Capvault (party of 3 to 4, 74-84): C4 + W1; B6 + W2; L1 + B5 + W1; E1 + W2; B8 + W2 | 6 (22) |
| **Wisplight Glade** | class, Ranger | 74-84 | W1, W2, W3, W2, W4 | four W2 posts round a pond; the Ferry Light | 8 (22) |
| **The Husk Hollows** | group, 3 to 4 | 80-90 | H3, H3 + W1, H4, H2 + L1 + W1, H3 + C2, E1 + H3 | Root Deeps (party): H3 + W1; H3 + P1; K2 + P1 + W1; H4 + P1; E1 + H3 + P1 | 8.1 (22) |
| **The Hydraling's Grove** | large, 4 to 8 | 85-90 | shelf: C4, B6, W2 | heart: Y1 + C4, three times; rope spot: Y1 + Y1 + W2; side dungeon: C5, B8, C6 | 8 (36) |

The heaviest moment is one group arriving at once. Two groups waking together is what the budget's spare room is for.

- **Gates:** every gate and first stretch is empty, with the first group out of sight (more than 9 tiles across, 7 up or
  down). The first group after it is always the ground's smallest.
- **Overwhelming on purpose (Jay, 2026-11-25), three places only:** the Roost Tree, the Rootmire's nest and the Grove's rope
  spot. A player of the ground's level should have to back out of them and come back stronger.
- **No two alike:** eight grounds, no two with the same lead habit in the same kind of place, and no ground where every
  group is the same size except the lone lurkers, broken by one mantis pair.
- **The first lesson:** Mantis Lea's single crawlers teach regrowth where it cannot hurt.
- **Respawn:** as the plan file has it today (90 to 150 seconds).
- **Group hunting:** the Hollows with the Root Deeps, the Fog Cellar and the Capvault, and the Grove for a larger party.

**The labyrinth** (three levels, 85 to 90, for a party): K1 + P1 at every stair, back 6 minutes after they fall. Between them,
level one H3; level two H3 and H3 + P1; level three H4, H3 + P1 and one E1 near the boss door. The stretch before the
Trunk's door is empty, so a raid can gather.

**Small game** for the open land, harmless, shy and worth almost nothing (at most 8% of a mantis's experience, no coins, no
material), never on roads or near a gate: the **Fernmouse** (threes and fours under ferns; compare with Tibia's Rabbit), the
**Glimmer Moth** (singles and pairs round lamps and glowcaps, out at night; compare with Butterfly) and the **Mist Heron** (alone
at the water's edge; compare with Flamingo).

### Who hunts where, solo and together

| Class | Solo path, levels 60 to 90 |
|---|---|
| Vanguard | Mantis Lea, Lurkfog Tangle, Fogwood Run, then Glowcap Dell for coins; Hollows with a party |
| Ranger | Mantis Lea, Fogwood Run, Glowcap Dell, Wisplight Glade |
| Arcanist | Batroost Thicket, Glowcap Dell, the Mire's outer pools |
| Mystic | Mantis Lea, Mosswallow Mire, Glowcap Dell |

**Why a group shines:** in the Hollows a tank turns the pack, one scorcher covers everybody's targets, and three people
finish a husk gone to ground that one person can barely dent. The Piper gives the group something to call out.

## 4. Named elites and roamers

Elites stand alone at the deepest spot of their ground and return 15 minutes after a kill. Roamers come out one at a time
every 30 to 50 minutes and stay 15. This is Floor 2's system, with new fights.

| Name | Where | Level | Health | What makes it its own |
|---|---|---|---|---|
| **Hollowgrin** (lurker) | Lurkfog Tangle | 74 | 4,200 | goes back into the fog twice, at 60% and 30%: follow the puffs, and it cannot heal while you keep finding it |
| **Old Quagback** (crawler) | Mosswallow Mire | 77 | 4,600 | carries four small crawlers on its back; each jumps off at a fifth of its health and they regrow, so do not leave them |
| **The Ferry Light** (wisp) | Wisplight Glade | 83 | 4,000 | blinks across the pond and back; two sweeping beams between blinks |
| **The Wandering Stump** (roamer, 60 to 75) | Lea, Run, Tangle | 70 | 3,800 | looks like a tree stump until someone comes within 2 tiles, then runs with its purse; corner it |
| **Old Nightcap** (roamer, 75 to 90) | Dell, Glade, Mire | 82 | 5,200 | a huge old bat; every 10 s it shakes loose a cloud that drifts one tile a second toward the nearest climber |

Health is Floor 2's elites (2,300 to 3,000 for 390 to 540-health kin) scaled to Floor 3's. One player at the listed level
should win in one to two minutes.

## 5. The two bosses

### 5.1 What lower-floor fights already ask, so these ask something else

| Boss | What it asks |
|---|---|
| Gate Hound | step out of a ring, or stand behind a pillar |
| Axe-Lord | step off marked tiles; survive the guards he calls |
| Horn Brute | bait a charge into a wall; stand apart |
| Crowned Aurochs | hide from a charge, kill two bulls, find the safe rows, step behind rings |
| Sluice Warden, Drain Matron | find the dry rows; walk away from friends |
| **Mossback Warden** | **strip its moss with the right spell; two bound climbers pull apart** |
| **Sleeping Trunk** | **split up and cut roots; go to a sleeping friend and wake them** |

**The lesson from the test parties** (`docs/playtests/2026-12-23-pl2-group-rules-bosses.md`): the Axe-Lord fight broke when
his guards reached the back line, and party damage fell from 204 to 52 a second. So on Floor 3 no boss sends loose monsters
at the back line. The Warden calls nothing. The Trunk's roots do not move or attack, and its only two husks rise beside the
tank, inside Rally Cry's 3 tiles.

**Both need a real tank.** Without Rally Cry each boss turns to a new climber every 6 seconds. Their plain hit takes under a
third of a Vanguard's health and most of a caster's. With it held (6 seconds, recast every 2) it stays on the Vanguard.
Companions are barred and there is no PvP in either room, as everywhere.

Health at the posted levels, before gear (health gained per level in `vocations.xml`, matched to the measured 365 for a
level 45 healer and about 900 for a level 50 Vanguard): level 72 caster about 500, Ranger 825, Vanguard 1,230; level 85
caster about 565, Ranger 955, Vanguard 1,425. **No warned hit may exceed 65% of a caster's health**, and every one gives at
least 1 second.

### 5.2 The Mossback Warden (field boss at the Pass)

**The floor it needs:** a clear middle of at least 14 x 12, so two bound climbers can get 7 tiles apart; the land's 40 x 30 with
four root buttresses fits, with the buttresses outside that middle.

**Posted: level 72, party of 4 to 5.** Health 45,000. Plain hit up to 340. Expected fight: about 3 minutes (four players at
the model's 304 damage a second need 148 seconds before coats and dodging).

A giant ape that has slept across the Pass so long a garden grew on its back.

| Phase | What happens |
|---|---|
| 1. 100% to 70% | Plain hits, and **Fists:** "raises both fists!" marks the 3 x 3 round its target. The tank steps out and back. 200 to 320 |
| 2. 70% to 35% | **The moss coat** (every 25 s) and **the binding vine** (every 20 s, never within 8 s of a coat) |
| 3. Below 35% | Coat every 18 s and vine every 14 s; the garden on its back blooms red |

- **The moss coat.** *Yell: "The moss thickens!"* It turns green, takes half damage and regrows 0.5% every 3 seconds. **Answer:**
  three scorching hits from anyone strip it (section 1). Stripped, it staggers and takes a quarter more damage for 8 seconds.
  A party that never learns this still gains ground (four players about 77 a second), but slowly.
- **The binding vine.** *Yell: "binds <name> to <name>!"* A green line joins two climbers, never the tank while anyone else is
  there. **Answer:** walk apart. At 7 tiles the vine snaps harmlessly. After 6 seconds it pulls both to the Warden and hits
  each for 200 to 300. A party of one or two never sees it.

*Taught to a tester party:* the tank holds the Warden by the arena's north wall. On "thickens", everyone uses a scorching
spell until the green goes. On "binds", the two named walk directly away from each other, then come back.

### 5.3 The Sleeping Trunk (floor boss)

**Posted: level 85, a raid: one party of eight, the most the room takes** (Jay, Q188). Health 120,000. Plain hit up to 420. Expected
fight: about 4 minutes (eight players at the model's 712 a second need 169 seconds, plus two root breaks and dodging). It was first
drawn for ten with 150,000 health; the pace is the same. Jay's word for floor bosses is raids (Q78).

**The idea:** the boss is part of the room. It is a stump as wide as a house, rooted in the middle of the hall, and it never
moves. You are not fighting a monster that chases you; you are fighting a place that is waking up.

**The tank still matters.** It lashes one climber anywhere within 8 tiles with a root. Rally Cry keeps that lash on the
Vanguard, who must stay within 3 tiles of it all fight.

| Phase | Its face | What happens |
|---|---|---|
| 1. 100% to 70% | both eyes shut | **Spokes** every 14 s |
| 2. 70% to 30% | one eye open | **Heartroots** at 70% and 45%; **the Yawn** every 25 s; Spokes every 16 s |
| 3. Below 30% | awake | two Rootbound Husks rise beside the tank, once; **double Spokes** every 12 s; the Yawn every 30 s |

- **Spokes.** *Yell: "The roots stir!"* Four straight lines of tiles, 9 long, run out from the Trunk like the spokes of a wheel:
  either north, east, south and west, or the four diagonals. 220 to 360. **Answer:** one step sideways, into the space
  between spokes. In phase 3 the second set lands 1.2 seconds after the first: step off, then step back.
- **Heartroots.** *Yell: "Its heartroots break the ground!"* Thick roots burst up around the hall, between the spokes: two for a party of up
  to 5, three for 6 to 8, at points picked afresh from the four each time. Each has 4,500 health, does not move or hit, and feeds the Trunk 150 health a
  second along a green line. **Answer:** split up and cut them; the tank and a healer stay. The other six clear three in about
  25 seconds. The healing never lifts the Trunk above the health at which they came, so a slow raid loses time, not the fight.
- **The Yawn.** *Yell: "The Trunk yawns... <names> fall asleep!"* One climber falls asleep, two in a party of 6 to 8. Never the one
  it is lashing, never two Mystics at once, never when only one climber is there. **Answer:** a friend who is awake steps next to
  the sleeper and wakes them. After 6 seconds alone, the sleeper wakes by themself, but loses 40% of their health, and the
  Trunk regains 1% of its own. Spokes never come while someone sleeps.

*Taught to a tester party:* pair up. The Vanguard stands south of the Trunk and casts Rally Cry on cooldown, the Mystic two
tiles behind. On "heartroots", pair one goes to the nearest root, pair two to the next. On "yawns", whoever is nearest walks
to the sleeper.

**The floor it needs:** the Trunk in the exact middle; clear floor for 9 tiles in all eight directions; four points for the
heartroots at (-7,-4), (7,-4), (-7,4) and (7,4) from the middle, off every spoke and open on every side (`f3_heartroot_1` to `_4`); two free tiles
beside the tank's spot for the husks. No doors for extra monsters and no safe spots are needed. The land's round hall, 34 across
with an outer ring, fits.

**The private repeat (1 to 5 players)** works by the same rules: two heartroots, one sleeper, no Yawn for a lone climber.

### 5.4 What each boss pays in experience

Matched to Floor 2's share of a level at the posted level, at the experience rate live since 2026-12-23:

| Boss | Share of a level | Base experience at the old 15x | At today's 4x |
|---|---|---|---|
| Horn Brute, Crowned Aurochs (for comparison) | 16%, 31% | | |
| Mossback Warden, level 72 | 16% | 2,650 | 10,000 |
| Sleeping Trunk, level 85 | about a third | 7,700 | 29,000 |

## 6. The climb from 60 to 90

**Sections 6.1 and 6.2 are the state before the fix**, kept to show why it was made. Section 6.3 says what was built.

### 6.1 What the tool said before the fix (`tools/balance.py`, 2026-12-23)

Floor 3 as a whole at level 75: 197 kills, 36,847 base experience and 14,000 gold an hour, 2,061 gold of supplies, **16.0
hours** from 60 to 90 (target 16; 10.7 for a fully rested character).

| Levels | Hours today | Hours with the fix in 6.3 |
|---|---|---|
| 60 to 65 | 3.2 (level 60 alone is 1.75) | 2.1 |
| 65 to 70 | 2.1 | 2.2 |
| 70 to 75 | 2.3 | 2.5 |
| 75 to 80 | 2.5 | 2.8 |
| 80 to 85 | 2.8 | 3.0 |
| 85 to 90 | 3.1 | 3.3 |
| **60 to 90** | **16.0** | **16.0** |

By ground, for one hunter at the middle of its levels, against the training ground:

| Ground | Level | Kills an hour | Base experience an hour | Against Mantis Lea | Gold an hour |
|---|---|---|---|---|---|
| Mantis Lea | 63 | 168 | 34,900 | 100% | 11,900 |
| Batroost Thicket | 66 | 213 | 30,700 | 88% | 15,100 |
| Fogwood Run | 68 | 164 | 39,700 | 114% | 12,900 |
| Lurkfog Tangle | 70 | 190 | 35,500 | 102% | 13,500 |
| Mosswallow Mire | 73 | 208 | 34,300 | 98% | 14,800 |
| Glowcap Dell | 77 | 211 | 35,800 | 103% | 14,900 |
| Wisplight Glade | 79 | 180 | 41,400 | 119% | 12,800 |
| Husk Hollows | 85 | 163 | 51,200 | 147% | 16,200 |

- The Hollows meet the group target (150%) and the Glade the class target (120%).
- The model kills one monster at a time, so it undersells the Thicket and the Mire. At the tool's 300-kill ceiling bats pay
  43,200, or 124%. The build must measure these two with the right class.
- Figures use today's monsters; the new group mix barely moves them. The tricks will slow kills a little: measure, then tune.

### 6.2 The problem: Floor 2 out-pays Floor 3

Experience is multiplied by 3 up to level 60, then by 15 from level 61 (`server/core-overrides/stages.lua`). The generator
made Floor 3's monsters worth less to fit that 15. Floor 2's were made for 3 and kept their size:

| At level 75, base experience an hour | |
|---|---|
| Floor 2's hunting monsters | 66,900 |
| Floor 3's hunting monsters | 36,800 |

- A level 61 to 90 character who **stays on Floor 2 reaches 90 in 8.8 hours**; moving up takes 16. Gold is nearly the same
  (13,500 against 14,000).
- The jump is also felt as a jolt: level 60 takes 1.75 hours and level 61 about 20 minutes.
- `balance.py --check` passes because it looks at each floor alone. Floors 4 to 10 do each beat the floor below.

### 6.3 The fix, and what is still proposed

**Points 1 and 2 are built (2026-12-23, Jay on Q178: "yes").** The multiplier is 4 from level 61 up
(`server/core-overrides/stages.lua`); Floors 3 to 10's monsters give what that needs (the average Floor 3 monster 645, it was 187); each
floor's planned hours are unchanged. `balance.py --check` now fails when a floor pays no more than the one below it at its first, middle or
last level. **Weapon Mastery is kept where it was:** its steps are counted in monster experience, so unchanged they would have put
Mastery 20 at level 69 instead of Jay's level 85. Every step now arrives at the character level it did before (`tools/gen_gear.py`
`style_thresholds`); up to level 60 nothing moves at all. Points 3 to 6 wait for their build steps.

**Played on a test copy** (`tools/climb_play.py`, level 62): one real kill of each ordinary monster of Floors 2 and 3 gave exactly
the table's experience, ten of ten. Then a 15-minute hunt on all 14 solo grounds, on today's placeholder Floor 3: Floor 2 paid 394,000 an
hour on average and Floor 3 580,000, **1.47 times as much**. The model says 1.87. The test hunter takes 2 seconds between kills where
the model allows 8, so both floors came out above the model (151% to 180% on Floor 2, 110% to 151% on Floor 3), and Floor 2's weaker
monsters gained more from it.

1. **Make the experience multiplier 4 from level 61 up, on every floor, in one change, before Floor 3's numbers are built.** The
   generator then recalculates every floor's monsters and keeps each floor's planned hours. Tried in memory: Floor 3 pays 1.9
   times Floor 2 at the same level, every later floor beats the one below it (1.1 to 1.7 times), and 60 to 90 stays at 16.0
   hours with no jolt. Keeping 3 the whole way also works, but pays an under-levelled climber more than twice Floor 2's rate
   (at level 45: 2.3 times, against 1.8 at the proposed 4). The life session found the same fault on its own.
2. **Add a line to `balance.py --check`:** fail when a floor pays less at its middle level than the floor below it. This fault
   would have been caught.
3. **Boss health and hits** from section 5 in place of the generator's (27,077 and 84,622 health today), kept in Floor 3's own
   table as Floor 2's are.
4. **Bats bite instead of shooting** (section 2).
5. **`TWISTS` stays as it is.** Scorching and going to ground are new scripts beside it.
6. **A softer mantis and wisp, and coins moved between monsters** (6.4).

### 6.4 Casters' supplies, once the old gear drops go

Floor 3's monsters today drop a few old pieces an outfitter buys for 1,800 gold. The life session's new gear ladder removes them,
which is right, but they were hiding a problem: without them a solo caster spends too much of an hour's income on supplies. The
limit is 60% (`SUPPLY_MAX_SHARE`). Worked out with `tools/economy_floor2.py`'s own formulas on section 3's laps, strong potions,
coins plus a tenth for materials:

| Ground (middle level) | Caster's supplies, today's hits and coins | With the change below | Caster keeps an hour |
|---|---|---|---|
| Mantis Lea | **68%** | 52% | 7,900 |
| Batroost Thicket | 36% | 43% | 8,900 |
| Fogwood Run | **69%** | 58% | 7,200 |
| Lurkfog Tangle | 57% | 52% | 8,200 |
| Mosswallow Mire | 42% | 49% | 7,700 |
| Glowcap Dell | 39% | 41% | 10,000 |
| Wisplight Glade | **70%** | 52% | 8,700 |

**The change:** the Bark Mantis hits for 90 (109 today) and the Lantern Wisp for 100 (119); mantises and wisps carry 115% of the
coins, lurkers 100%, bats and crawlers 85%. The Vanguard and the Ranger stay between 16% and 36% on every ground.

- Casters at level 60 sit at 55% in Mantis Lea, so the first hunt is safe. Below its levels the Glade is still too dear for
  them (66% at level 60), which is fair: it is the Ranger's ground from 74.
- The model counts neither the new tricks nor area spells, which pull in opposite directions. Fogwood Run at 58% has the least
  room, so build step 10 measures it first.

### 6.5 Hunting tasks in the pace (Q170)

Jay, 2026-12-23, as the lead passed it on: "do 1 at 100% 2 at 70% and then a fifth like we planned from there." So **each day the first
task handed in pays 100% of its kills' experience, the second and third 70%, every later one a fifth.** The 16 hours above are for
hunting without tasks. With a task always running (80 of one monster, about 25 minutes), at the working multiplier of 4:

| Hunting a day | 60 to 90, always with a task | Share of the 16 hours |
|---|---|---|
| no tasks at all | 16.0 | 100% |
| 1 hour | 8.9 | 56% |
| 2 hours | 10.1 | 63% |
| 3 hours | 11.0 | 69% |
| 4 hours | 11.6 | 73% |
| 8 hours | 12.2 | 76% |
| *a flat fifth for every task, for comparison* | 13.3 | 83% |

- Model only: ordinary monsters, no walking back to hand in, no rested bonus. With the rested bonus as well (the first 3 hours of a
  day), 2 hours a day comes to 7.7 hours in all, about half the plan.
- **The faster pace is accepted.** Jay: "accept the faster pace. we can always adjust later if it turns out to not be the right call".
  So no floor gets longer base hours for this. Every row is under the 80% line for task hunters in `balance.py`
  (`TASK_CLIMB_FLOOR`), and so is Floor 2 (8.9 to 12.2 of its 16 hours); the session building Q170 settles that line.
- At 3 times instead of 4 the figures are the same within 0.1 hours, so Q178 does not change this.

## 7. What makes a kill worth it (for the life session to price)

Every monster drops one material, worth about a tenth of its coins, as on Floor 2. The names were agreed with the life
session on 2026-12-23; it sets the prices. Weapons and armour by rung are in the life session's file: hunting monsters carry
common pieces, the elder, husk and guards uncommon, named elites rare, bosses the best.

| Monster | Material | Chance, most at once | Something to hope for |
|---|---|---|---|
| Bark Mantis | bark plate | 15%, 1 | |
| Spore Bat | spore sac | 12%, 1 | glows: a light or cooking use |
| Moss Crawler | moss mat | 15%, 1 | potion ingredient |
| Fog Lurker | lurker barb | 15%, 1 | |
| Lantern Wisp | wisp glass | 14%, 1 | coins: a money monster, with the bats |
| Rootbound Husk | husk splinter | 20%, 1 | the group ground's shard and gear drop |
| Moss Elder | elder burl | 30%, 1 | first real chance at a good piece |
| Grove Hydraling | hydraling tooth | 30%, 2 | rare: one flower bud in each head's colour, a set of three |
| Barkmask Keeper | mask splinter | 15%, 1 | rare: a whole mask to wear or hang |
| Barkmask Piper | bone reed | 15%, 1 | the same mask |
| Hollowgrin | lurker barb | always, 3 | a named piece for the Vanguard |
| Old Quagback | moss mat | always, 4 | a named piece for the Mystic |
| The Ferry Light | wisp glass | always, 3 | a named piece for the Ranger |
| The Wandering Stump | elder burl | always, 2 | purse of about 10 minutes' gold, a keepsake, a title |
| Old Nightcap | spore sac | always, 4 | the same, its own keepsake and title |
| Mossback Warden | warden's shellmoss | always, 2 | its flower as a house plant that blooms at night |
| Sleeping Trunk | waking knot | always, 3 | the floor's best weapons, a sapling for the garden, a rare pet that follows you out |

(The husk's piece is not called "heartroot" because the Trunk's heartroots are something players must cut.)

- **Feel, not only prices:** a husk killed while gone to ground should burst apart; a stripped Warden sheds its garden over the
  floor; a hydraling's scorched neck smokes. These cost little and are what a player tells a friend.
- **For pets:** the Moss Crawler, Spore Bat and Lantern Wisp are the natural ones to want as a pet. The life session decides.
  Pets never fight or draw a monster, so no number here allows for them.
- Coins per kill are the same for all five hunting monsters today (71). I ask for mantises and wisps at 115%, lurkers at
  100%, bats and crawlers at 85%: the floor's average is unchanged (section 6.4 says why).

## 8. What the testers must learn (`tools/nightrun/` and the client autopilot)

| New thing | The rule to teach | Where |
|---|---|---|
| Scorching | keep one scorching spell for a plant that shimmers green; know each class's from the client's spell list, not from words | `spellkit.py` |
| Husk gone to ground | switch everyone's target to it at once | `party.py`, the autopilot |
| Mantis blades | step off marked tiles; marks already reach the client as "pilot marks" | new words in `WARN_WORDS` |
| Spore clouds | do not stand in one; pull the swarm along | the autopilot, as other harmful ground |
| Hidden lurkers | treat a fog puff as a monster; never count a fog pocket as clear | `head.py` |
| Wisp blink | pick the same wisp again; do not chase beyond its posts | the autopilot |
| Elder's vine wall | fight on, or burn or break it; not "stuck" | `head.py`, the stuck watch |
| Piper and Keeper | target order: Piper, then Keeper | `party.py` |
| Hydraling heads | save a scorching spell for "a head falls" | `party.py` |
| Moss coat | on "The moss thickens", scorch until stripped | `WARN_WORDS`, `party.py` |
| Binding vine | on "binds A to B", A and B walk apart to 7 tiles, then return | a new kind in `WARN_WORDS` |
| Spokes | on "The roots stir", step off the marks; twice in phase 3 | `WARN_WORDS` |
| Heartroots | pairs go to the nearest root; the tank and healer stay | `party.py` |
| The Yawn | the nearest one awake walks next to the sleeper; the sleeper does nothing | a new kind in `WARN_WORDS` |

Also: both bosses in `NEEDS_PARTY` (`head.py`) so a lone tester stays out, both in `party.py`'s fight list with a gathering
point, `f3_hollows` and the Grove refused to lone testers (their type already does this), a line in `coverage.json` for each
new script, and `python tools/nightrun/night.py selftest`. The dodge self-check must read the new boss script too, so an
attack nobody yells about is caught.

## 9. Build order

One session each. Real task numbers come from `board.py next task` when the lead adds them to the roadmap. **Every step's
Done-when includes:** `python tools/balance.py --check` passes, `tools/test_boot.sh` boots clean, `check_names.py` and
`check_records.py` are clean, and testers can play what was added.

| Step | What | Also done when |
|---|---|---|
| 1 | **Done 2026-12-23. The experience fix** (6.3, 1 and 2): stages, the new check, all floors regenerated | the check fails on a planted fault; a level 62 test character earns more an hour in Mantis Lea than in Floor 2's Cutthroat Mesa |
| 2 | **Floor 3's own table** (`tools/floor3_monsters.py`, as Floor 2's): the groups of section 3, the two Barkmasks, boss numbers, biting bats | needs the land's grounds; a tester of the right class hunts each class ground for 15 minutes at its middle level |
| 3 | **Regrowth and scorching** | each class kills a crawler at level 73 and a husk at level 85, scorched and not, within 15% of section 1's times |
| 4 | **Tricks, part one:** mantis, bat, lurker, wisp | a solo kill of each at its ground's lowest level |
| 5 | **Tricks, part two:** husk, elder, hydraling, Keeper, Piper | a party of four at level 85 clears one lap of the Hollows and kills a hydraling |
| 6 | **Elites and roamers** | each killed by one player at its listed level |
| 7 | **The Mossback Warden** | killed by a party of four at level 72, with a coat stripped and a vine snapped in the log |
| 8 | **The Sleeping Trunk** | killed by one party of eight at level 85, with roots cut and a sleeper woken in the log; the private version by five |
| 9 | **Tester rules** for the whole floor (section 8; each step above adds its own, this one joins them) | a tester party goes from the Floor 2 stair to the Trunk |
| 10 | **Tuning** from the measurements: Thicket, Mire, kill times, boss fights | every class ground within 10% of its target for its class |

Step 1 is done; step 3 can start before the land is ready. Steps 4 to 6 need 2 and 3; 7 and 8 need 3 and the two arenas.

**Art runs beside it**, sketches first for Jay: the Sleeping Trunk, the Mossback Warden, the Rootbound Husk and the Fog Lurker
first, because their fights depend on how they look (eyes opening, the coat, sinking roots, fog). Then the rest.

**Engine points to prove early (step 3 and 4), because the design leans on them:**
- that a script can stop a monster's own healing; if not, the script does the healing itself at the same rate;
- that a hidden lurker cannot be targeted, yet still notices climbers;
- that "asleep" (no moving, no casting) can be put on a player and lifted early by script.
