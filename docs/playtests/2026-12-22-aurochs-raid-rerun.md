# The Crowned Aurochs raid, rerun with the testers fixed (FW4), and the Bullrun Canyon party walk (HL2), 2026-12-22

All on a raid test server of its own (`tools/raid_server.sh`: `/root/sbraid`, ports 7671/7672/8680, database
`spirebound_raid`), so Jay's server and the night server were not touched. Ten Pilots at level 55 with Floor 2 tier-3
gear and potions, run by `tools/raid_play.py`. Logs and pictures are local, in `.local/review/fw4_rerun/` and
`.local/review/canyon_party/`. No boss or ground numbers were changed.

## 1. What was wrong with the testers, and the checks

The first raid (round 8, live) was worthless as a measurement. Six tester faults were found and fixed, the first three
on the lead's list and three more that the reruns showed. Each has a check.

| Fault | Fix | Check |
|---|---|---|
| A third of the spells (232 of 729) were cast with no target. The boss's charge moves it by teleport, the server drops the target, and the client never attacked again. | When the server says "You need a target", the Pilot attacks the boss again. | `raid_check.py logs`: raid 4 had 55 such casts of 374, each followed by a fresh attack. |
| The charge dodge guessed a line through the target. The server's charge runs along the nearest of eight compass directions, three tiles wide, so Pilots "dodged" and were still hit. 32 big hits landed just after a charge yell. | The client now works out the charge's tiles exactly as the server does. | `raid_check.py lane` compares the client's lane with the server's own code, tile for tile, on 435,600 tiles (0 differ). A planted copy of the old guess is caught (27,616 differ). Raids 2 to 4: 2, then 1 such hit. |
| Ranged Pilots stepped back only from their own target. The Mender, healing with no target, stood next to the boss. | A ranged Pilot steps back from any monster next to it. | Blows from 1 tile on the casters: 7 in raid 1, 3 in raids 2 and 4. |
| The casters never raised their mana shield. The fight kit (`/pilot fightkit`) did not list Mana Ward or Mist Veil. | The kit now lists the shield, and the client keeps it up. | Raid 1: no shield cast. Raid 2: 15 cast, 106 blows taken on mana. |
| The quake-ring dodge stepped Pilots onto the inner ring before it landed. In raid 2 the rings hit 37 times in the last phase. | A Pilot now waits until the inner ring has landed, then steps onto it before its own ring lands. | `raid_check.py selftest` compares the client's ring timing with the server's. Raid 4: 1 ring hit (57 damage). |
| `/pilot level` raises the level only. The level-55 Pilots fought with sword 17 to 20, distance 16 to 27 and magic level 12 to 14, so the Vanguards and Rangers dealt 0.4 to 3 damage a second. | `raid_play.py skills` writes level-55 skills into the raid database (Vanguards sword 75, Rangers distance 78, casters magic level 52). **These are an estimate:** the night testers' own skills at level 29 to 30 (sword 59, distance 62 to 63, magic level 36 to 37), raised along Tibia's curve. | Raid 4 dealt about 46 a second per Pilot. |

Also: the Bulwark, a Vanguard, is now told to fight next to the boss instead of keeping its distance like the casters.

## 2. The kill time

| Raid | Testers | Result |
|---|---|---|
| 1 (live, round 8) | as they were | wiped at about 70% |
| 2 (raid server) | the first four fixes | all ten lived through phases 1 and 2 (about 8 minutes), then all died in 80 seconds once the boss's enrage began, at 23% |
| 4 (raid server) | all six fixes and level-55 skills | **killed in 240 seconds (4.0 minutes), no deaths** |

Raid 3 found no boss in the hall after raid 2's wipe, so the server was restarted for a fresh spawn.

In raid 4 phase 1 (to 65%) took about 104 seconds, phase 2 (the herd, to 30%) about 91 and phase 3 (the cracked
crown) about 45. The ten dealt 109,950 damage, about 460 a second, or 46 a second each, against the model's 590 (59
each). The model's 3.1 minutes is close: real players with better rotations than the Pilots would land between 3 and 4
minutes.

**The enrage timer matters more than the kill time.** For a raid of eight or more the Aurochs enrages after 8 minutes,
and then hits 50% harder for every 30 seconds. Raid 2 dealt about 160 a second, so the enrage reached it at 30% and
wiped it within 80 seconds. A raid of real level-55 players is safe if it deals more than about 230 a second (half the
Pilots' rate). One under-skilled or under-geared will not finish.

## 3. Can one charge kill a full-health caster? (the open game question)

The numbers on the raid server:

- **A level-55 caster:** 415 health and 1,510 mana. A level-53 caster has 405 health, and a level-56 one 420. The
  script's note that a caster has "about 500 health at level 50" is wrong: it is 395.
- **The charge:** 300 to 460 on paper. The 40 charge-sized hits measured landed between 294 and 450, middle 347. Two
  of the 40 (5%) were 415 or more.
- **Armour:** caster armour does not reduce a charge (marked-tile hits ignore armour).
- **With the shield up**, every blow comes off mana: 1 mana a point, 0.9 at shield rank 2 and 0.8 at rank 3. The
  biggest charge costs 460 mana, about a third of the pool. In raids 2 and 4, 142 blows on shielded casters came off
  mana. No shielded caster with mana left died to a charge.
- **The casters who died** in raid 2 died after their mana had run out under the shield, during the enrage (the Magus
  had 29 mana left, then lost 182 health). The killers were the enrage and the empty mana, not one charge.

**Answer:** a properly geared caster at the hall's level with the shield up and mana in hand is not killed by one
charge. Without the shield, about 1 charge in 20 (the rolls of 415 or more) kills a full-health level-55 caster
outright, but only if it stands in a warned lane.

**Recommendation for Jay:** keep the numbers. The charge is warned a full second ahead, its lane shows on the ground,
and the shield, the casters' core skill (Q155), covers it. The only change worth making is the script's note (it
should say 415 health at level 55, with the shield taking every blow).

## 4. Bullrun Canyon, a party walk at its level (HL2)

Bullrun Canyon is a group ground (levels 52 to 60, for 3 to 4 players). The party was four Pilots at level 56, one of
each class: Vanguard, Ranger, Arcanist and Mystic. They had level-55 skills, tier-3 Floor 2 gear, 80 health potions
and 200 mana potions each. The Vanguard led the solo round-8 route (the gate, the hub, then both crowd spots in every
corner) and the other three assisted it from range, healed between corners. It took 41 minutes.

| | Vanguard | Ranger | Arcanist | Mystic |
|---|---|---|---|---|
| Lowest health | 62% | 44% | 75% | 56%, then died |
| Mana potions | 46 | 166 | 0 | 134 |

- Kills: the Vanguard's count was 201. Each client counts every kill it sees, so the four counts don't agree.
- The gate and the hub were quiet. The north-west, north-east and south-east corners were walked out to their far
  crowd spots with no death.
- **One death:** in the last corner (south-west) the party met up to 22 monsters in sight, Stonehide Bulls among them.
  The Mystic had used its mana (134 mana potions) and its shield was down. Nine stood next to it and it died at
  (2074, 1079, 7). The other three finished the route.

**HL2 stays open.** The walk's standard is "without dying", and the Mystic died once at the Canyon's busiest spot.
Whether a group ground's far crowd may cost a party its healer is the lead's call. No ground numbers were changed.

A solo walk had already shown how hard the Canyon is: round 8's lone Vanguard 56 died after 291 kills. The economy
note for J5b is the casters' mana: the Mystic drank 134 mana potions and the Ranger 166 in about 40 minutes.

## 5. Still unproven without real players

- The skills a real level-55 climber has (the raid used an estimate), and so the true kill time.
- Whether ten real players dodge the stampedes and rings as the Pilots now do, and whether they keep their shields up.
- Whether a party of eight keeps its healers alive through the enrage when it is slow.
