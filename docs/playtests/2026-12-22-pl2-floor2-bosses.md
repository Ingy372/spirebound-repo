# PL2, Floor 2's two bosses at their level (2026-12-22, night)

The lead's brief: the Horn Brute and the Crowned Aurochs, each at its posted level and party size, played by Pilots
carrying a real player's supplies, numbers per phase, and a recommendation for any that cannot be killed. No boss
numbers were changed.

**Stopped part way.** At about 21:20 Jay told the lead: "do not run the testers again. i need to examine that system
and try it to refine it." The raid Pilots are that system, so the Crowned Aurochs raid was stopped 52 seconds in (boss
at 94%), its clients closed and the raid server stopped. The Horn Brute was measured in full; the Aurochs was not.

## How it was played

- **Server:** my raid test server (`tools/raid_server.sh`; Jay's live server and the night server untouched), on
  today's code including the testers' party fixes (1aa62d01: the healer heals first, warning marks, the cornered
  Ranger). `dev_bosslog.lua` (raid server only) logs each boss's health, phase and position every 5 seconds.
- **Players:** `python tools/raid_play.py realkit <level> <n>` makes each Pilot the night testers' "real player" of
  that level (`tools/nightrun/prove.py`): health, mana and capacity of the level, Armoury pieces, purse and the
  tester's least supplies. New for Floor 2:
  - **Skills at level 45** (`SKILLS_45`, an estimate between the testers' own at 30 and FW4's estimate at 55): sword 68
    and shielding 63; distance 71; magic level 47 and 46.
  - **A boss trip's potions** from Highrest's quartermaster (`BOSS_SUPPLY_F2`), on top of the least: Vanguard 50
    strong health and 20 mana; Ranger 40 strong health and 30 strong mana; casters 15 strong health and 70 strong
    mana. They cost 6,870 to 9,285 gold.
  - **Gear:** Floor 1's Armoury pieces (the real-player model has no Floor 2 Armoury yet) plus Floor 2's class quest
    weapon and armour at tier 3 (`/pilot gear 3 2`).
  - **Two limits:** the purse model (ECONOMY.md) ends at level 31, so the level-31 purse was used (about 31,000 to
    35,000 gold, an underestimate). The real-player Armoury is Floor 1's only.
- **Clients:** autopilot clients drawing 10 frames a second (the raid client's own frame-rate setting); four, then
  three, then ten for the stopped raid.
- **Gathering:** the Brute's gathering spot lies inside its arena, so it saw the party while they were still forming
  up. Each fight began a few seconds before the fight plan was sent, as a party walking in would start it.

## Horn Brute (posted: a party of 3 to 5 at about level 45; 36,000 health)

The Brute has no numbered phases; it calls its herd at 70% and 35%, so the fight is split there.

| Party | Kill | 100-70% | 70-35% (first herd) | 35-0% (second herd) | Deaths |
|---|---|---|---|---|---|
| 4 at level 45 (one of each class) | **117 s** | 26 s, about 415 a second | 50 s, about 250 a second | 41 s, about 305 a second | 0 |
| 3 at level 45 (Vanguard, Ranger, Mystic) | **173 s** | 46 s, about 235 a second | 60 s, about 210 a second | 67 s, about 190 a second | 0 |

Damage taken and supplies:

| Party | Pilot | Lowest health | Taken a minute | Potions drunk |
|---|---|---|---|---|
| 4 | Vanguard | 60% | 876 | 1 health, 15 mana |
| 4 | Ranger | 29% | 206 | 1 health |
| 4 | Mystic | 100% | 0 | 8 mana |
| 4 | Arcanist | 100% | 0 | 6 mana |
| 3 | Vanguard | 73% | 468 | 15 mana |
| 3 | Ranger | 71% | 55 | none |
| 3 | Mystic | 100% | 0 | 17 mana |

- Telegraphed hits (charge and stamp, 140 or more) that landed: 6 in the party of four (4 on the Vanguard, 2 on the
  Ranger) and 1 in the party of three. The Pilots dodged 8 to 12 times each. The Brute crashed into rocks and
  staggered as the design intends.
- The model said five players deal about 275 a second and kill it in "a little over two minutes". Four dealt about
  300 a second, and three about 205.
- The herd calls are where the time goes: the party's damage falls by about 40% while grazers are out.

**Verdict:** it can be killed at its level by the smallest posted party, with few potions and no deaths. If anything
it is easy: the party of four used 2 health potions in all. **Recommendation: keep the numbers.** Two cautions:
- The Pilots' skills at 45 are an estimate.
- Real players with fewer than perfect dodges will take more of the 240-380 charges.

If Jay wants it to feel like a boss rather than a speed bump, the lever is the herd calls (more grazers, or a third
call), not health. That is his call, so nothing was changed.

## Crowned Aurochs (posted: a raid of about ten at level 55; 110,000 health)

**Not measured.** Ten level-55 real players with the boss trip were logged in and in the hall. The fight was
stopped on Jay's word 52 seconds in, at 94%, with no deaths. Only six had yet been counted in the room, so even
that much says nothing about the kill.

The one measurement there is is FW4's rerun earlier today (`2026-12-22-aurochs-raid-rerun.md`): ten Pilots at level
55 with tier-3 gear, given potions and level-55 skills, killed it in 240 seconds with no deaths:
- phase 1: 104 s;
- phase 2: 91 s;
- phase 3: 45 s.

FW4's kit was not the real-player kit (its potions were handed out and its armour was not the Armoury's), so the
same run with the real-player kit is still owed. It waits for Jay's word on the testers.

**On paper** (the brief allows the model without clients):
- The model has ten level-55s dealing 590 a second, which is 3.1 minutes for 110,000 health, plus phase 2's
  half-damage while a bull lives.
- FW4 measured 460 a second.
- The enrage for a raid of 8 or more comes at 8 minutes, so a raid dealing under about 230 a second meets the enrage
  before the end. That is half of what FW4's raid dealt.

No recommendation to change it.

## Left to do

- The Aurochs raid with the real-player kit, once Jay allows the testers again. The setup is ready:
  `realkit 55 10`, `setup 55 aurochs 10 3`, `fight 600 10 aurochs`, `phases 10 aurochs <time>`.
- The real-player model needs a Floor 2 Armoury and a purse past level 31 before Floor 2's numbers are fully a real
  player's (the testers' session owns `prove.py`).
- The Brute's gathering spot (`SPOTS["brute"]` in `tools/raid_play.py`) should move outside its arena, so the fight
  begins only when the plan is sent.
