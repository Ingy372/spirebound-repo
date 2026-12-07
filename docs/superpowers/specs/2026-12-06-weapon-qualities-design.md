# Weapon qualities (2026-12-06)

Status: approved by Jay, 2026-12-06 ("yes to all your calls, start the build"). The shape is Jay's decision (quotes below). The numbers and the smaller rules are Claude's calls, listed in
section 8 and in `QUESTIONS.md` Q135; Jay can veto any of them. Roadmap task QA5. This replaces the six weapon kinds
of `2026-11-27-weapon-review.md` sections 3.1 to 3.3 (WA3, WA4, WA7). Everything else in that review stays.

## 1. What Jay decided

- 2026-11-27 (Q105), on six weapon kinds per class: "i dont like this idea. its getting into to many systems and to
  complex for an average person. you can change it to different qualities of weapon, poor, average, etc, to the
  highest quality. that will help to extend certain grinds if thats the goal of this system."
- 2026-11-27 (Q79): "B". The reward weapon is a bit better than the shop's; rare drops and the top qualities are best.
- 2026-12-06, his worry: "im not trying to make it so complex players cant understand it or a full decent set of
  gear is all but un-grindable because you have to hit the lottery to get the right combination to drop".
- 2026-12-06, his answer to the small version: "i like the 4 categories oppose to 6. i also agree that that it gives
  rise for players to grind and be excited when they get the drop they've been pushing for. i dont want the game to
  hold your hand, i just want it to be balanced and fair."

## 2. Goals, non-goals, anti-goals

**Goals**
- A weapon drop is something to be excited about, and something worth selling to another player.
- One word a new player understands at once.
- A long hunt for the best copy that a patient player always finishes.

**Non-goals**
- No quality on armour, shields, quivers or any other slot. Armour stays exactly as it is.
- No new weapons, no new art. Quality is a word and a number on the weapons that exist.
- No change to tiers, shards, familiarity, the bond rule, awakening, retune or re-issue.

**Anti-goals** (the design has failed if any of these is true)
- A weapon rolls more than one random thing.
- The best quality can only come from luck with no limit on how unlucky a player can be.
- A player who never gets a lucky drop cannot finish Floor 1 or keep up in a party.
- A new player needs a guide to read their weapon.

## 3. Approaches considered

- **A. Drop the idea.** Costs nothing; weapons keep tier, familiarity and awakening. But nothing a monster drops is
  ever a better weapon, so there is no drop to push for. Jay chose against this.
- **B. Quality on every gear slot.** The usual MMO way. It is exactly the lottery Jay does not want: a full set would
  need a top roll five times over.
- **C. One quality word, weapons only, with a limit on bad luck (chosen).** One roll, one number, and the hunt for
  Masterwork has a counted end.

## 4. The rule

Every Spirebound class weapon (the main weapons and the rare named ones in `WEAPONS`, `tools/gen_gear.py`) carries
one of four qualities. Ordinary Tibia weapons from shops and monsters have no quality, and neither has the donation
shop's starter weapon.

| Quality | Strength | Where it comes from |
|---|---|---|
| Poor | 5% weaker | common drops |
| Average | the weapon as it is today | Captain Dorrow's quest weapon, re-issues, drops |
| Fine | 5% stronger | uncommon drops; the Weaponsmith can refine an Average weapon to Fine |
| Masterwork | 10% stronger | rare drops from the floor's dangerous monsters only; never made |

- **One number.** Quality multiplies the weapon's single power number:
  `power = (1 + base + tier * step + awakening) * (1 + FAM_BONUS * familiarity) * QUALITY[q]`
  with `QUALITY = {poor: 0.95, average: 1.00, fine: 1.05, masterwork: 1.10}`. For Vanguard melee weapons the attack
  written on the item follows it (rounded, at least 1 point apart between neighbouring qualities).
- **It never changes by itself and never fails.** Quality stays on the weapon through trades, the depot, death and
  restarts, like tier. Familiarity still resets for a new owner; quality does not.
- **Tier still matters more.** One Floor 1 tier is worth about 3%, so Masterwork is worth about three tiers. An
  Average weapon at tier 5 beats a Masterwork one at tier 2.
- **A Poor drop is good news early.** Before the level 10 quest weapon, a Poor class weapon beats every shop weapon
  (but not the donation starter). After level 10 it is something to sell or salvage.
- **No level needed for a quality.** The tier levels (Q86) are the only gate.

### How the name reads

The quality word goes in front of the name, Average too (Jay, 2026-12-06: "make average weapons say "average". it may be confusing to some players when they see no wording for the weapons quality"). Look text: "You see a Fine Hearthguard
Sword (tier 3). Familiarity 6/10 with Aldra." An awakened weapon keeps its awakened name with the quality in front.
The loot message for Fine and Masterwork is coloured, and a Masterwork drop is announced to the party.

## 5. Where they drop

- **Poor and Average:** from the ordinary monsters of every Floor 1 hunting ground from level 6 up, never the gate.
- **Fine:** from the harder half of the grounds, the caves and the group grounds.
- **Masterwork:** only from elites, mini-bosses, the Gate Hound, the Axe-Lord and the Arbiter's one-of-a-kind
  monsters. Nothing a solo player farms safely gives one.
- **Which weapon:** half the time a weapon of the killer's own class, otherwise a random class. Wrong-class drops are
  what gets traded (weapons trade hand to hand, as today). The rare named weapons (Briarguard Sabre and its three
  sisters) keep their own sources and now always come as Fine or Masterwork, which settles the "free upgrade"
  problem in the review (C2): they are strong because of their quality, not on top of it.
- **Pace, for the generator to solve** (targets checked by `tools/balance.py --check`, like the shard rates):
  - a weapon of any quality for your own class: about once every 2 hours of hunting at your level;
  - Fine for your own class: about once every 8 hours;
  - Masterwork for your own class: about once every 40 hours of group or elite hunting.
- **A limit on bad luck (the fairness rule).** Each character keeps a hidden count of dangerous kills (the Masterwork
  sources above) since their last Masterwork drop. The chance grows with the count, and at the cap the next such kill
  drops a Masterwork weapon of their own class. The cap is set so the unluckiest player waits no more than twice the
  average. This is the same idea as the shard pity timers already in the game. It is not shown in numbers; the
  Weaponsmith hints at it ("the Spire owes you one").

## 6. The Weaponsmith

- **Refine** (one new line in his list): Poor to Average, and Average to Fine. It never fails. Poor to Average costs
  about what tier 2 costs; Average to Fine costs about what tier 5 costs (Flawless shards and gold), so it is a real
  goal and a shard and gold sink, not a shortcut. **Masterwork cannot be made.**
- **Salvage:** any quality weapon you do not want can be broken down for shards (Poor: one Rough; Average: one Cut;
  Fine: one Flawless; Masterwork cannot be salvaged by mistake: he asks twice). Tier is lost; use retune first.
- **Retune already solves the painful case.** A player with an Average weapon at tier 4 who finds a Fine copy moves
  the tiers across (minus one, as today). Awakening and familiarity are not moved: a better copy means bonding with
  it and, for awakening, another boss kill. That is the grind Jay asked for.

## 7. How it sits beside the rest

- **The checklist stays one sentence.** The "Next upgrade" window gains one line, shown only after the level 10
  weapon: "A finer copy of your weapon drops from <ground>" and, once Fine, "Masterwork: only the Spire's most
  dangerous creatures carry one."
- **Ceiling between floors.** The floor rule (a fresh Floor n+1 weapon is 92.5% of a maxed Floor n weapon) is
  measured Average against Average. A maxed Masterwork Floor 1 weapon is therefore worth keeping about an hour or two
  longer on Floor 2, no more. `balance.py --check` must prove a fresh Average Floor 2 weapon passes a maxed
  Masterwork Floor 1 weapon within 5 hours of Floor 2 hunting.
- **Ascension** (WA6, Q112) is now exact: an Ascended weapon is as strong as a **Fine** weapon of the next floor
  ("one step below the best quality"), plus its own perk.
- **The Arbiter.** One-of-a-kind monsters are a Masterwork source; its ledger records quality drops, and the
  tripwires treat a flood of Masterwork weapons like a flood of gold.
- **The wiki** shows each weapon's four strengths and where each quality drops (pace numbers and the bad-luck limit
  stay off it).
- **Existing weapons** on characters and in depots become Average.

## 8. Claude's calls (Jay can veto; Q135)

1. The spread: 5% weaker, as is, 5% stronger, 10% stronger.
2. Masterwork only drops; the Weaponsmith stops at Fine. This keeps the top drop exciting, as Jay wants.
3. The limit on bad luck for Masterwork, hidden, at twice the average wait.
4. Half of weapon drops are for your own class, half for others.
5. The rare named weapons always come Fine or Masterwork.
6. Salvage for shards.
7. ~~Average shows no word in the name.~~ Changed by Jay, 2026-12-06: Average shows its word like the others.

## 9. For the builder

- `tools/gen_gear.py`: `QUALITY`, the drop tables and pace solver, refine and salvage costs, generated into
  `SpireGearData`; `tools/balance.py --check` gains the pace targets, the ceiling check in section 7 and the
  "Average tier 5 beats Masterwork tier 2" check, and must fail when a test entry breaks one.
- `lib/spirebound/gear.lua`: quality in the item-stored state beside tier (default Average for items without it),
  in the power number, the melee attack and the name and look text.
- Drops through the real loot path (monster death), with the per-character count for the bad-luck limit in storage.
- The Weaponsmith: refine and salvage through his real dialogue. The "Next upgrade" window's extra line.
- Wiki generator and the Arbiter's ledger and tripwire.
- Tests through the real game path: a weapon of each quality obtained from its real source by test characters; the
  bad-luck limit seen to pay out at the cap; refine and salvage at the NPC; a quality weapon traded hand to hand
  keeps its quality and resets familiarity; one of each seen in the client.
- Floor 1 only. Floor 2's weapons take the same rule from the same table when Floor 2 work resumes.

## 10. Builder's notes (2026-12-06, QA5; the smaller calls are Q137)

- Masterwork sources in the build: the six named elites (`MASTERWORK_ELITES`), the Gate Hound, the Axe-Lord, the hidden
  beasts (`SpireTrophies`) and the Arbiter's one-of-a-kind monsters (`SpireArbiter.ones`). Grey Alpha and Bandit
  Captain lead packs on solo grounds with a 450 s respawn, so they drop Fine like the other harder-ground monsters.
- An elite kill counts only up to `OVERLEVEL` (10) levels above its ground's top level (no safe farming).
- Every fighter on a dangerous kill (the damage map) rolls with their own hidden count (`mw_count`); ordinary drops go
  into the corpse for its owner, Masterwork straight to each fighter. A second, flat roll gives a Masterwork of another
  class (for trading). The cavebot's penalty blocks both.
- Section 7's ceiling check counts the fresh Floor 2 weapon with its free field temper (tier 1): on familiarity alone a
  fresh Average Floor 2 weapon tops out at 1.71 against a maxed Masterwork Floor 1 weapon's 1.77. With the temper it
  passes after 3.5 hours.
- `tools/balance.py --check` reads the drop numbers back from `gear_data.lua`, so a stale or hand-edited table fails;
  `--selftest` proves a too-strong Masterwork, a 3x bad-luck limit and a 4x drop table all fail.
