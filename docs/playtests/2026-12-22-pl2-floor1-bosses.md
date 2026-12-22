# PL2, Floor 1's two bosses at their level (2026-12-22, evening)

The lead's brief: the Gate Hound and the Axe-Lord, fought by four Pilots at level 30 carrying a real player's supplies,
on a test server of my own. The night testers' party got the Axe-Lord to 71% in 4.2 minutes and wiped; the Vanguard
drank 27 health potions and ran dry. The question: is that the boss, the supplies or the play? No boss numbers changed.

## How it was played

- **Server:** my raid test server (`tools/raid_server.sh`: its own folder, ports and database; Jay's live server and
  the night server untouched), on today's code, including the testers' potion and area-spell fixes. A new test-only
  script, `dev_bosslog.lua` (raid server only), writes each boss's health, phase, enrage and position every 5 seconds.
  `python tools/raid_play.py phases` turns that and the Pilots' logs into the numbers below.
- **Players:** `python tools/raid_play.py realkit 30 4` makes each Pilot the night testers' own "real player" of
  that level (`tools/nightrun/prove.py`): health, mana and capacity of the level, the Armoury pieces it may wear, the
  economy model's purse, and its supplies:

  | Class | Health potions | Mana potions | Other |
  |---|---|---|---|
  | Vanguard | 25 | 8 | |
  | Ranger | 20 | 15 | 300 arrows |
  | Arcanist | 4 | 70 | |
  | Mystic | 4 | 70 | |

  Skills are the night testers' own, trained by playing to level 29 and 30: sword 56 and shielding 51; distance 60;
  magic level 39 and 36. Each Pilot also wears its class quest weapon and armour at tier 5, the most a level-30 player
  can wield and what the plan's check assumes.
- **Graphical clients were needed:** the server-side load bots only deal flat damage. They cast no spells, dodge
  nothing and drink nothing, so they can't tell the play from the supplies. Four autopilot clients and one server ran;
  all were stopped at the end.

## The Gate Hound: killed at its level

Posted for level 24 and a party of three (`lib/spirebound/climb.lua`).

| Party | Kill time | Deaths | Potions |
|---|---|---|---|
| 3 Pilots at level 24, tier 3 (Vanguard, Ranger, Mystic) | 37 s | 0 | 13 mana potions (the Mystic) |
| 4 Pilots at level 30, tier 5 | about 16 s | 0 | 1 |

- At level 24 the Pilots used the night testers' level-30 skills, so the kill is a little generous.
- In the level-24 fight the tank had the hound in sight only 15% of the time. The hound fought the Ranger and the
  Mystic, and they killed it alone; the Vanguard took no damage and got no kill credit. Even so, the fight is easy.

## The Axe-Lord: not killed by four, in three fights

The plan's figure (`tools/gen_gear.py` BOSS_CHECK, Jay's Q78 "Keep him a raid"): a raid of 9 at level 30 with tier-5
quest weapons kills his 60,000 health in 140 s. The same model gives four players 316 s (5.3 minutes). His enrage for
four players comes at 16 minutes, so it is never the limit.

| Fight | What changed | Lasted | Boss left | Deaths |
|---|---|---|---|---|
| 1 | a real player's supplies | 265 s | 35% | Vanguard and Ranger (out of potions); the casters stood idle after |
| 2 | the same, the Mystic kept within 5 tiles of the tank | 173 s | 68% | Vanguard and Ranger |
| 3 | about four times the supplies (tank 100 health potions) | 389 s | 70% | all four |

### Fight 1, per phase (the clearest)

| | Phase 1 (100% to 60%) | Phase 2 (his guards, 60% to 35%) |
|---|---|---|
| Time | 105 s | 155 s |
| Damage dealt | 224 a second | 94 a second |
| Vanguard: damage taken a minute | 2,396 | 1,333 |
| Vanguard: potions | 15 health, 7 mana | 9 health, then none left, died |
| Ranger: damage taken a minute | 769 | 1,231 (his guards) |
| Ranger: potions | 6 health, 12 mana | 16 health, then none left, died |
| Arcanist: mana potions | 20 | 20 |
| Mystic: mana potions | 26 | 29 |

- **The Vanguard:** took 2,000 to 2,900 damage a minute in phase 1 in every fight (fight 2: 1,928; fight 3: 2,863).
  A health potion heals about 140 to 150, so standing alone he needs 13 to 19 potions a minute. A real player
  carries 25: about 1.5 to 2 minutes of tanking. In fight 3 he had 100 and lasted 6.5 minutes.
- **The Mystic:** drank 55 of its 70 mana potions in 4.4 minutes, so it runs dry at about 5.5 minutes.
- **Kill time at the pace seen:** phase 1 at 224 a second, then 94 a second through his guards, gives about
  105 + 223 + 160 s, roughly **8 minutes**. That is with the party staying alive and the boss in the open.
- In fights 2 and 3 the boss spent most of the fight in the hall's north-west corner (1217-1218, 1015), and the
  party's damage fell to about 105 a second.

## So: the boss, the supplies or the play?

**Mostly the boss, as designed.** Four level-30 players can't carry him. His blows cost the tank 2,000 to 2,900 health
a minute, and a real player's 25 potions last about 2 minutes. Even with four times the supplies, the back row was
lost to the parts of the fight a raid spreads out (his guards, the marks on random players). That is what Q78 asked
for: "Keep him a raid", tuned for about nine.

**The supplies are what a real player carries,** and they decide when four players lose, not whether.

**The play still has four tester faults.** Each makes the measurement worse than a real party would do:

1. **The Mystic heals too little.** It heals a party member only below 65%, and the tank drinks from 65%, so the
   tank's potions always go first. Its mana goes on attack spells. Fight 1: no heals from 11 tiles behind. Fight 2:
   5 heals in 3 minutes from within 5 tiles. The night report says the same: "owned but never cast: Springtide,
   Mend Other".
2. **The red-smoke marks can't be seen** (known from the night run: the client gives scripts no way to read a magic
   effect on a tile). A mark hits for 150 to 260 every 6 seconds; it killed the Mystic (295 health) at 61% in fight 3.
3. **A ranged Pilot gets trapped in a corner.** In fight 3 the Ranger stood in the corner (1217, 1015) with the boss
   between it and the open floor. It tried to step back through him for 4 seconds and died.
4. **The tank loses a moving boss:** the Gate Hound was in its sight 15% of the time.

The first three are rules in the testers' client file, `client/modules/game_autopilot/autopilot.lua`, which the
night-run session holds. They are for that session to fix. I changed only my own raid settings: the healer's leash
in `tools/raid_play.py`.

## Recommendation for the lead (no boss numbers changed)

- **The Gate Hound:** passes PL2 at its posted level.
- **The Axe-Lord:** keep his numbers. He is a raid boss by Jay's own answer (Q78), and four players at level 30
  failing is the design working. PL2's row for him should be a raid of nine at level 30 (two parties), fought
  after tester faults 1 to 3 are fixed. Otherwise a raid result is spoilt by the same faults, and a wipe would be
  read as the boss being too hard.
- If friends are expected to reach him on a weekend in fours, that is a change to Q78, so Jay's call. The numbers
  for him: four level-30 players would need the tank's damage taken cut to about a third (a real player's
  25 potions over an 8-minute fight), or about 8 minutes of healing from one Mystic. A worth-checking question:
  does the Journal tell a party of four that the hall wants a raid?

## What stays unproven

- The kill time for four players with good healing: no fight lasted past phase 2.
- A raid of nine at level 30 against the plan's 140 s.
- The level-24 hound fight used level-30 skills.

## Files

- `tools/raid_play.py`: `realkit`, `phases`, the Floor 1 bosses (hound, axe), the party of three or four as one of
  each class, the tank's home on the boss's spawn, and the healer's leash of 5.
- `tools/raid_server.sh`: sets SPIRE_BOSSLOG=1.
- `server/data-spirebound/scripts/spirebound/dev_bosslog.lua`: new, test servers only.
- The Pilots' logs: `.local/review/pl2/` (local only).
