# Spell progression without sword skills (design, roadmap SP2, Q166)

Jay, 2026-12-21: "we also need to look at spell progression since we have removed the sword skill system".

This is the design only. Nothing in the game changes until the lead says so (part 2 builds it).

## 1. What is wrong today

Sword skills were shelved on 2026-12-11 (`docs/superpowers/specs/2026-12-11-sword-skills-shelved-design.md`). Every class had three of them from level 1, free to use, and they filled the first levels. With them gone:

- **One attack until level 11 to 13.** Every class presses one attack spell for its first ten levels or more. The second one comes at 12 (Vanguard, Ranger, Arcanist) or 11 (Mystic).
- **The casters got nothing back.** The damage the sword skills dealt was measured and folded into weapon hits and spells for the Vanguard (x1.4 at level 10, x2.8 from level 22) and the Ranger (x1.6 to x2.0). The testers' Arcanist and Mystic never used their wand and rod skills, so their measured share was 0% and their fold is x1.000. A real player did use them.
- **The Vanguard hits one monster at a time until level 33.** Its sword skills had a frontal cut and a spin from level 1.
- **The Mystic's rod finisher healed the party.** Its next party heal is Mass Mend at level 36.
- **Levels 45 to 60** hold one spell every five levels, against one every two or three levels before.

Already settled and not touched here: both casters have a mana shield at level 7 for 20 mana (Jay, Q155), and casters may spend more on mana than they earn "as long as the burn isnt ridiculous" (Jay, Q154).

## 2. The aims

1. A second attack by level 8 for every class.
2. Something new of the class's own about every five levels up to 60.
3. Casters brought level with what the fold gave the fighters.
4. A Vanguard area attack near level 20.
5. A Mystic party heal near level 20.
6. Levels 45 to 60 filled.
7. Each class keeps its own feel: the Vanguard holds and controls, the Ranger keeps distance, the Arcanist burns areas, the Mystic heals. No class gets another's signature.
8. Nobody levels faster than the fastest class does today.

## 3. How it is done

- **Seven spells move to an earlier level**, numbers unchanged. Moving costs no art and no new names.
- **Eleven spells are new** (Vanguard 4, Ranger 2, Arcanist 3, Mystic 2). Each uses a kind of spell the game already has (a hit, a cone, a line, a ring, ground that burns, a party heal) and effects we already have.
- **The casters get a damage step in the same place the fighters got theirs** (the fold table in `tools/balance.py`): nothing up to level 10, rising to x1.30 at level 22 and held there. Section 5 says why that shape and that number.
- Every new attack shares the 2-second attack cooldown all attack spells share. A new spell is a choice in that slot, never an extra hit on top.

## 4. The ladders, level 1 to 60

Each table lists the class's own spells in the new order, with today's level beside the new one. An empty last column means the spell is unchanged. The six shared utilities (Kindle, Wayfinder, Cleanse, Skystep, Hearth Ration, Quickstep, levels 8 to 16) and the style abilities (earned through the style tree, not by level) are unchanged and left out.

### Vanguard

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

### Ranger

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

### Arcanist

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

### Mystic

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

### The new spells' numbers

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

## 5. The casters' step

**What the testers measured after the fold** (`docs/playtests/measure/after.json`, damage dealt per hour):

| Level and ground | Vanguard | Ranger | Arcanist | Mystic |
|---|---|---|---|---|
| 10, Sproutling Glade | 27,000 | 21,300 | 23,900 | 23,900 |
| 15, Wolf Copse | 58,100 | 60,500 | 35,400 | 42,100 |
| 22, the Bandit Road | 62,500 | 63,400 | 34,400 | 46,500 |

At level 10 the four classes are level. From 15 on the casters deal 55 to 75% of what the fighters deal, and over the three grounds they kill about a quarter slower (378 and 412 kills an hour against 547 and 512). That is the same shape as the fold: small at level 10, growing to level 22.

**The step:** the Arcanist's and the Mystic's own damage to monsters (wand or rod hit, and spells) is multiplied by x1.00 up to level 10, rising in a straight line to **x1.30 at level 22**, and held from there. It goes in the same table as the fighters' fold and is checked the same way.

- It is not full parity (that would take about x1.5 for the Arcanist). Casters hit many monsters at once and Jay called them "much easier to hunt solo and hunt large masses", so they stay a little behind the fighters on one monster.
- It costs no mana, so a caster needs about a fifth fewer mana potions per kill. That eases the burn Jay accepted in Q154 without touching potion prices.
- Above level 22 nothing has been measured for any class. The number is held, as the fighters' is.

**The second element at level 6** matters too: two different elements in a row on one monster set off an Elemental Clash (+25%, already in the game). Today the Arcanist can do that from level 12 and the Mystic from 11 (Sapdrain); with this ladder both can from level 6.

## 6. Leveling speed

**What `balance.py` can and cannot show.** `python tools/balance.py --check` passes today and will pass unchanged with this design. Its model has one hunter for all classes (damage per second 4 + level, 8 seconds to reach the next monster, at most 300 kills an hour) and does not read the spell list. So it proves the per-floor targets (Floor 1: 12 hours, Floor 2: 16 hours) are untouched; it cannot see a spell change. The honest proof is the measuring tool built for the fold.

**Why the fighters cannot speed up by much.** Spells are a small part of a fighter's damage: 7 to 13% for the Vanguard and 10 to 23% for the Ranger in the measured runs; the rest is the weapon. Every new fighter spell deals no more per monster than a spell the class already has at that level and uses the shared 2-second slot. The one real gain is against packs: Crescent Cut and the earlier Whirlwind hit up to three and eight monsters. Estimated at up to 5% more damage in a pack, nothing on a single monster.

**The casters do speed up, on purpose,** to the fighters' pace and not past it (about +25% kills an hour at levels 15 to 22, a little at levels 6 to 12 from the earlier Clash).

**The check for part 2** (added to `balance.py --check` beside the fold's):
- `night.py measure` again on the same three Floor 1 grounds: Vanguard and Ranger kills an hour within 10% of today's; Arcanist and Mystic may rise but must not pass the fighters' average; no class drinks clearly more mana.
- The measuring tool stops at level 22. Two Floor 2 grounds (levels 40 and 52) are added to it so the 45 to 60 spells are measured too, before and after.
- If the casters come out above the fighters, the x1.30 comes down. Nothing else has to move: experience per kill, monster health and the floor targets stay.

## 7. Judgement calls (every number here is Claude's call, Jay can veto)

1. The second attack at **level 6** (the aim was "by 8").
2. Giving both casters a **second element at 6**, which opens Elemental Clash six levels sooner.
3. Whirlwind at **19** with its weak numbers unchanged ("deliberately weak" in the spell design: the Vanguard stays the hardest class alone).
4. The casters' step: **x1.30**, starting above level 10, full at 22, and not full parity.
5. Springtide at **60% of Mass Mend's** healing, 90 mana, 4-second cooldown.
6. All eleven new spells' damage, mana and cooldowns (table in section 4).
7. **Two** new spells per class in 45 to 60 (one for the Mystic, which already has five there), not more.
8. The limit of **5%** on what a fighter may gain against packs.
9. Leaving every level above 60 alone.
10. Measuring Floor 2 at levels **40 and 52**.

## 8. Art needs (listed, not made)

- **No new effects.** Every new spell reuses an effect already in the client (table in section 4).
- **Eleven spell icons** for the spell list and action bar, one per new spell.

## 9. What part 2 would touch (for the lead)

- `lib/spirebound/spells.lua`: seven levels changed, eleven rows added, one new small shape (three squares in front).
- `tools/balance.py`: the casters' step in the fold table, the new checks; `fold_data.lua` regenerated.
- `tools/gen_spellbook.py`, wiki and website regenerated; `DESIGN.md` 5.3b and `docs/design/spells.md` updated; the Portuguese and Spanish spell lines.
- Tests through the real cast path for each new spell and each moved level; tester rules and coverage so each class's testers cast them; `night.py selftest`; the boot test; the measurement before and after.
- The before and after ladders on the approvals page for Jay.
