# Floor 1's last levels and its evening loop (2026-12-07)

Status: Claude's design, built the same night (Jay asleep; the lead session asked for it from the Floor 1 content
inventory, `docs/reviews/floor1-content-inventory-2026-12-07.md`, gaps 1, 8 and 10). Everything here is
**(Claude's call, Jay can veto)**. Nothing changes a decision of Jay's: no new map, no new art, no Floor 2 content, the
sword skills untouched (gap 10 is a question for Jay, Q-number in `QUESTIONS.md`).

## 1. The problem

- **Levels 31-35 are the floor's longest band** (3.0 of 9.4 plan hours, about four real hours) and open nothing:
  no ground, quest, task, elite, boss or gear step.
- **After the story the evenings thin out**: tasks, daily chests, ground timers and rare rolls. The Spire Chronicle
  stops at chapter 2 on Floor 1; collections have no goal; the secret-count titles past 10 need other floors.

## 2. Goals and limits

- A level 30-35 player always has something new and harder to do on Floor 1, alone or with a party.
- Built only from what exists: the 16 grounds, their monsters and looks, engine abilities, existing items.
- The plan's hours hold: Dusk hunting pays at most half again what the floor's top solo ground pays, so levels 31-35
  stay at least about two hours by the model.
- The danger limits hold: a Dusk pack is, to a level-33 hunter, no more dangerous than the ground's own deep band is
  to a hunter of the ground's level (`tools/balance.py` budgets).
- Only each ground's gate stays quiet: no Dusk pack spawns within the gate's quiet band.

## 3. Dusk writs (levels 30+)

**Who and where.** Quartermaster Reyne at the Stair Camp sells a **Dusk writ** (say `dusk`) to a player of level 30
or more, once every 20 hours, for a fee that is about ten minutes of the top ground's gold (a gold sink). The player
names one of eight grounds: Burrow Hills, Wolf Copse, Reedmarsh, Thornsnap Hollow, Shard Fields, the Bandit Road, the
Old Quarry, the Fallen Bastion.

**What it does.** For 45 minutes that ground turns to its evening version **for the writ holder and their party**:
- while one of them is inside the ground (past its gate), a **Dusk pack** of the ground's own monsters comes out near
  them every so often (never near the gate, never more than a set number alive);
- Dusk monsters are the ground's own kinds, marked "Dusk-touched" in the kill message, with more health and harder
  hits, scaled from the ground's level to level 33, and each ground's packs have **one new trick** (below);
- every Dusk kill pays extra experience (so the ground is worth a level-33 hunter's time) and rolls the ground's
  **Dusk loot line**: coins, and chances of Hearth Shards, a Beacon Ember or a treasure map (existing items only);
- after 30 Dusk kills the ground's **Dusk elite** comes out: a named monster that appears only then (reusing an
  existing look, no new art). Killing it finishes the writ: a **Dusk Mark** for everyone in the party who helped and
  is level 30+, plus the elite's own drop (cut and flawless shards, and the elite's Masterwork weapon chance).
- If the 45 minutes run out first, the writ ends without a Mark (the kills' loot is kept).

**The eight tricks** (engine abilities only):

| Ground | Dusk elite | The packs' trick |
|---|---|---|
| Burrow Hills | The Undermother | *Undermine*: a hurt Dusk mole vanishes and comes up beside another party member |
| Wolf Copse | Duskfang | *Pack howl*: when one Dusk wolf is hurt, every Dusk wolf near it speeds up |
| Reedmarsh | Old Siltjaw | *Undertow*: a Dusk snapper's bite can slow you hard for a moment |
| Thornsnap Hollow | Gloamthorn | *Seed burst*: a Dusk thornsnap leaves poison on the ground where it dies |
| Shard Fields | The Dimming Prism | *Refract*: a Dusk shardling throws part of the damage it takes back at its attacker |
| The Bandit Road | Lanternless Kett | *Ambush*: Dusk packs come out right beside you, not ahead |
| The Old Quarry | The Grey Foreman | *Rockfall*: a shadow marks a tile under a Dusk fighter's target, then rock falls there (step off) |
| The Fallen Bastion | Vigil-Captain Ossery | *Rally*: when a Dusk fighter falls, the others near it heal |

**The weekly track.** Dusk Marks add up per week (reset Monday): 3 Marks pay task points and cut shards, 6 Marks a
flawless shard. Lifetime titles at 10 and 30 Marks ("Duskwalker", "Warden of the Dusk").

## 4. The last story: "After the Last Page" (levels 31-35)

Three short quests from Archivist Maren, after The First Climb, that send the player back through the floor at dusk.
1. **The Long Shadow (31).** Maren has a note from Brother Tam: the First Climb hunted the wilds at dusk to toughen
   up. Take a Dusk writ from Quartermaster Reyne and finish it.
2. **Linnet's Warning (33).** Read Linnet Marsh's route notes again in Wolf Copse ("the stair is watched from above as
   well as below"), defeat Dusk-touched monsters in two different grounds, and tell Captain Dorrow.
3. **The Last Watch (35).** The garrison of the First Climb still keeps a dusk watch: defeat the Grey Foreman in the
   Old Quarry and Vigil-Captain Ossery in the Fallen Bastion, then report to Quartermaster Reyne at the Stair Camp,
   the last stop before the Axe-Lord. Reward: experience, gold, a flawless shard and the title "Last of the Watch".

## 5. Tasks for the band

Taskmaster Rhen adds two level-30 tasks: 60 Dusk-touched monsters (any ground), and 2 Dusk elites. Paid within the
task rule (at most 30% of what the hunting time earns), counted only on Dusk kills.

## 6. The evening loop

- **Spire Chronicle**: two Floor 1 chapters go in after chapter 2 (seven chapters, the old 3-5 become 5-7):
  3 *Hearthgate's Own*: level 30, finish The First Climb, 10 hunting tasks, 10 bestiary entries.
  4 *Dusk on the Wilds*: 3 Dusk writs, level 35, 20 bestiary entries, the last story done.
  Records made before the change are re-read once, so nobody loses or skips a chapter.
- **Floor 1 bestiary** (Journal tab "Bestiary", `!bestiary`): every Floor 1 monster has an entry that fills by kills
  (ordinary monsters 100, elites, roamers and Dusk elites a few). At each third of the page a cosmetic: the title
  "Field Naturalist", then the aura "Hunter's Tally", then the title "Floor 1 Bestiarist".
- **Trophy shelf**: the Journal counts the Floor 1 keepsakes and trophies a character holds (4 hidden-beast trophies,
  4 roamer keepsakes, the Chronicle Cup); a full shelf gives the title "Keeper of the Shelf".
- **Secret titles on Floor 1**: DESIGN.md 8.1 already promises "Cartographer" for every secret on a floor; it now
  exists per floor ("Cartographer of Floor 1" for all of Floor 1's secrets).
- **Tonight** (Journal tab, roadmap N5, Q58 not changed): one page with what this evening offers: the Dusk writ and
  the week's Marks, the hunting task, today's unopened ground chests, the next ground timers, a roamer that is out, a
  world event or the boosted creature, the Season Path dailies. At least three of them are always open to a level-30
  player.

## 7. Numbers

`tools/gen_dusk.py` writes `lib/spirebound/dusk_data.lua` from the Floor 1 economy model
(`data/economy_rewards.csv`) and `tools/balance.py`; `balance.py --check` runs its checks: Dusk experience and gold
per hour against the top ground, each pack against the ground's danger budget, the band's hours, task pay, the weekly
track's worth.
