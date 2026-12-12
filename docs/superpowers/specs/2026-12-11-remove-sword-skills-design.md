# Removing sword skills (design, 2026-12-11)

Jay, 2026-12-11: "the more i evaluate the sword skills the more i think we should remove them. theres no purpose. players already have spells and are use to playing tibia the traditional way."

Status: **Jay's decision; details below are Claude's call and Jay can veto them (Q156).** Built after the 2026-12-11 playtest, not before.

## What goes

- The sword-skill bar in the client (Ctrl+1 to 6), the combo counter, and every sword skill of all eight weapon kinds (48 skills), wand and rod "spellblade arts" included.
- The combo rule (opener, link, finisher, +30%) and the shared one-second skill cooldown.
- Every mention: the Journal, Guide Pell, the starter letter, the wiki page, the website's Vocations page, the beginner guide, the daily task "land 25 sword skill combos", the weapon ascension reward "combo window +1 s", the Portuguese and Spanish lines.

## What must not get worse

Today a Vanguard's and a Ranger's damage comes mostly from sword skills. Taking them out with nothing else changed would make both classes much weaker and every hunting ground slower.

- **The rule:** with sword skills gone, each class at each level kills at the same speed as it does today. The lost damage is folded into what Tibia players already use: the basic weapon hit for all classes, and the class's own attack spells. The generator (`tools/balance.py`) owns the numbers; `balance.py --check` and a night of the self-playing testers (kills per hour and deaths per ground, before and after) are the proof.
- **No new spells are added to replace them.** Each class already has about 30. The best-looking sword-skill effects are reused on existing spells where one lacks a look of its own.
- Weapon kinds still differ, the Armoury's way (2026-12-09 design, 4.4): swords defend best, axes hit hardest, clubs sit between; bows fast, crossbows heavy, thrown weapons need no bag space; each wand and rod its own element.

## Things that leaned on sword skills

| Thing | Today | After |
|---|---|---|
| Twin Fang trial (Floor 8, Vanguards, three per season) | needs 1,000 finished sword combos; gives an off-hand strike and 3 exclusive skills | needs sword skill 80 and 1,000 kills with a sword in hand; gives the off-hand strike and one exclusive spell (Fang Storm) |
| Weapon ascension reward | combo window +1 s | a small attack speed bonus with that weapon (number from the generator) |
| Daily task "land 25 combos" | counts combos | "kill 60 monsters with spells or weapon" (same points) |
| Style tree passives | none are sword-skill only | unchanged |
| Self-playing testers | use the bar | use weapon and spells only; coverage line updated |

## Not changed

Spells, the style tree, weapon tiers, quality, familiarity, awakening, the Armoury plan.

## Open for Jay (Q156)

Remove every sword skill (recommended), or keep a handful of the favourites as ordinary spells learned by level?
