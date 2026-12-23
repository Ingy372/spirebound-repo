# Two findings from the week's evidence (2026-12-23): Taskmaster Rhen's refusals and the Axe-Lord's last phase

Both are findings, not changes to the game. Rhen's needs a tester fix, which the night-testers session (which holds
`tools/nightrun/`) is asked to make; the Axe-Lord's needs nothing in the game.

## 1. Taskmaster Rhen refused the testers 12 times (ARBITER_REQUESTS.md, item 4)

**The game is right; the tester is at fault.** Rhen's answer, "Finish your current task first, or cancel it.", is the
one-task-at-a-time rule (`SpireTasks.canTake`, `lib/spirebound/tasks.lua`), and the line tells the player both ways out.
The message stays as it is.

Why the testers asked anyway (night run 2026-12-23_1344_party, `.local/nightrun/runs/.../*_head.log`):

- The run plays the four prepared characters (Pilot Dusk Vanguard, Ranger, Arcanist, Mystic, level 30). They are kept
  from run to run, and so is the hunting task each took in an earlier run (the game saves it with the character).
- Each new tester starts with no memory of a task (`self.task = None`, `head.py`). On its town trip it asks Rhen for its
  ground's task, he refuses because the character still holds the old one, and the tester logs "refused" and tries
  another ground's task an hour later. Every refusal in the run is that: Ruin Archer, Ruin Sentinel and Field Shardling,
  four testers each.
- The proof of rule 7 (`prove.py p_task`) clears the character's tasks before it starts, so the proofs never met it.

**The fix (tester side, for the night-testers session):** in `task_errand`, when Rhen answers "Finish your current task
first", say `cancel` and then the wanted monster in the same talk, note "an earlier run's task dropped", and take the
new one as usual. Clearing `spirebound-tasks` for the four characters at the start of a run (as `p_task` does) would
also do it. Either way the refusal line should not come back.

## 2. The Axe-Lord's last phase turned on the Arcanist (raid run 7e0539d9)

What happened (`docs/playtests/2026-12-23-pl2-group-rules-bosses.md`, the fight with seven): in phase 3 the tank took no
damage, and the Arcanist took 2,400 a minute and fell to 6%. The boss died with no deaths in the hall.

**Is phase 3's target choice as designed?** Yes. DESIGN.md (the Floor 1 boss line) gives phase 3 a long curved blade and
a 3-tile line attack, nothing about whom he chases. The code matches it:

- the line (every 6 s, 220-360 a tile) is aimed from him toward the furthest player in the room
  (`bosses_floor1.lua`, phase 3), so it punishes a back line standing in a row behind the tank;
- whom he walks to and hits is the same in every phase: the nearest player (`strategiesTarget = { nearest = 100 }`),
  with a 15% chance to switch every 6 s (`changeTarget`), in `monster/floor1/axe_lord_of_the_stair.lua`. Nothing in
  phase 3 changes it.

So the Arcanist got him either because it was the nearest once the tank lost him, or on the 15% switch.

**Should Rally Cry hold him?** Yes, and it can. Rally Cry challenges every monster within 3 tiles for 6 s, bosses
included, and since 2026-12-22 a hold puts a challenged monster back on the caster five times a second
(`SpireTauntHold`, `scripts/spirebound/spells.lua`), so neither his script nor the engine's switch takes him off the tank
while it lasts. Its cooldown is 2 s, so a tank that recasts within the 6 s keeps him for the whole fight. In this fight
the tester tank cast it only when standing by him (the new rule), the hold ran out once he stepped away after the
Arcanist, and it was not recast.

**Finding:** the game works as designed. The gap is the tester tank's rule: recast Rally Cry before the 6 s hold ends,
and when the boss leaves it, step back within 3 tiles and recast. That is the night-testers' work. Whether phase 3
should hit the back line harder or softer is Jay's to judge with Q188 (one party of eight); nothing is changed here.
