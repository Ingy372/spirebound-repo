# Hireable companions: help for the climber who plays alone (roadmap AI4, 2026-12-21)

**Status: for Jay's approval. Nothing is built.** The two choices only Jay can make are Q163 and Q164 in QUESTIONS.md.

Jay's plan for AI (2026-11-29, `docs/design/ai-roadmap.md` section 4): a companion a solo player can hire to fill a
party slot, so solo players can do group content (his own worry: early playtests may be one or two people). Weaker than
a real player, so real groups stay better, and never counted for first kills.

## What a player sees

- **Where:** at the Company Board (the Stair Camp's notice board, `!company`, the Journal), a new choice: *Hire a
  companion*. Highrest gets the same board when Floor 2's opens.
- **Who:** three kinds, matching the roles a group needs: a **shieldbearer** (holds monsters' attention with a taunt and
  a heavy guard), a **mender** (heals the one who hired it and its fellow companion) and a **striker** (melee damage).
  Each wears a plain look of its kind, made by the art pipeline and shown to Jay first.
- **For how long:** one hour of play (time logged out does not count). It follows its hirer, fights what its hirer
  fights, and leaves when the hour ends, when its hirer dies, logs out or goes into town, or on `!dismiss`.
- **When it falls** (the lead's call, 2026-12-22, Jay can veto): a companion killed in a fight comes back beside its
  hirer after two minutes with the rest of its hour (its time does not run while it is away); one that falls three
  times in ten minutes waits five minutes instead (`SC.FALL_WAIT`, `FALL_LIMIT`, `FALL_WINDOW`, `FALL_LONG` in
  `scripts/spirebound/companions.lua`).
- **How many:** up to two at once, only for a climber whose party has at most two real players. A party of three or
  more real players cannot hire: the companion is for the one or two who would otherwise be stuck.

## How strong, and what it costs (Claude's calls, numbers from `tools/balance.py`)

- **Strength:** about 60% of a real player of the hirer's level in its role: its health, damage and healing scale with
  the hirer's level from one table in `tools/gen_monsters.py`. No potions, no spells beyond its role's two or three, no
  loot of its own.
- **Gold:** an hour's hire costs about 10% of an hour's hunting income on the hirer's floor, priced by
  `tools/balance.py` like every other sink.
- **Experience:** each companion takes a party member's share of the experience, and that share is lost. A solo climber
  with two companions keeps a third of the experience; a real party of three gets two thirds each (with the party
  bonus). So a real group always earns about twice as much per head, which keeps people looking for each other.

## Where companions go, and where not

- **Yes:** every hunting ground including group and large-group grounds, the party caves and the Underkeep.
- **No:** floor bosses' first kills (the Gate Hound, the Axe-Lord and every floor boss until its floor's first kill),
  the private repeat halls of a floor boss, and anything that carves a name on the Monument or gives a first-finder
  title. A companion never counts for boss credit, the Monument, first-kill loot, the Last Blow, or the Arbiter's
  "company" moment.
- **Never in PvP:** a companion cannot attack or be attacked by players, and does not stop its hirer from being
  attacked; it is ignored by the skull and cursor rules.
- **Not with the cavebot:** while its hirer's cavebot is on, a companion stands still and fights nothing, so nobody can
  leave an unattended three-character army farming.
- Secrets: a companion never triggers or records a secret, and the Arbiter never sends it anything.

## How it is built (for the build session)

A companion is a summoned creature with its hirer as master (as the Mystic's summoned Wolf Companion already is), not a fake
player: it takes no account slot, no game window (the three-windows rule is untouched) and no party place in the
engine. The experience share, the cavebot rule and the boss-room refusals are written in one script with in-game tests.
Its fighting is plain scripted behaviour, the same for everyone, so it is cheap, predictable and the same with or
without the AI key.

**Talk (the AI part):** at launch, companions speak only fixed lines (a greeting, low health, a kill, leaving). If Jay
wants them to talk freely, the same small model as Ask the Arbiter can give them a voice later, under the same caps;
the model would only talk, never choose who to fight (Q164).

## How it will be tested (the roadmap's Done-when)

- In-game tests: the price, the hour, the experience share, the party-size limit, the refusals (boss first kill,
  Monument, PvP, cavebot).
- A solo test character on the test copy hires a shieldbearer and a mender through the real Company Board window and
  clears a group ground's loop (`tools/loadtest.py review`), with its experience per hour written beside a real party
  of three on the same ground.
- The night testers learn to hire one when they hunt alone on a group ground (`tools/nightrun/`).

## Not in this design

Companions that level up or keep gear, companions that trade or loot, companions on the market, renting another
player's character.
