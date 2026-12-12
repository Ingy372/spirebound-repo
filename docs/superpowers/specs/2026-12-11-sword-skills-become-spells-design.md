# Sword skills become spells (design, 2026-12-11)

Jay, 2026-12-11, first: "the more i evaluate the sword skills the more i think we should remove them. theres no purpose. players already have spells and are use to playing tibia the traditional way." Then, on the plan to take them all out: "no no. we dont need to take out all the skills. the skills are techincally spells arent they? so just swap the name from sword skills back to spells."

Status: **Jay's decision: the abilities stay, the separate "sword skill" system goes.** The details marked (Claude's call) are in Q156 and Jay can veto them. Built after the 2026-12-11 playtest.

## What is true today

- Each of the 48 sword skills is already a spell under the hood: it is cast by saying its words, like any spell.
- Three things make them a system of their own: (1) they are **not** in `!spells`, the wiki's spell pages or the spell counts, and are called something else everywhere; (2) they sit on their own six-button bar (Ctrl+1 to 6) that changes with the weapon in hand; (3) the combo rule: opener, link, finisher within 4 seconds makes the finisher hit 30% harder, with a counter on the bar.
- They cost no mana and need the right kind of weapon in hand (a sword's three only with a sword).

## What changes

1. **One name.** The words "sword skill" and "skill bar" go from everything a player reads. They are spells: listed in `!spells` and on the wiki's and website's spell lists with the rest, each marked with the weapon it needs ("with a sword"), at the level it is learned (level 1 for the first three per weapon; 60, 100, 150 for the later ones).
2. **The combo rule goes (Claude's call).** It is the one part that is not how Tibia plays. The finishers keep their punch: the 30% is folded into their own damage by the generator so no class kills slower (measured with the testers before and after).
3. **The six-button bar stays as a plain quick bar (Claude's call):** it shows the spells of the weapon in your hand, so a new player has them without setting up hotkeys. No combo counter, no opener/link/finisher labels.
4. **Still free of mana and still tied to the weapon (Claude's call):** changing either would change every class's damage and mana budget.

## Things that leaned on the old system

| Thing | After |
|---|---|
| Twin Fang trial: needs 1,000 finished combos | needs 1,000 monsters killed with a sword in hand; its three exclusive abilities stay, as spells |
| Weapon ascension reward "combo window +1 s" | a small attack speed bonus with that weapon |
| Daily task "land 25 combos" | "cast 25 weapon spells" (same points) |
| Journal, Guide Pell, starter letter, wiki, website, beginner guide, Portuguese and Spanish lines | reworded; the wiki's sword-skills page folds into the spell pages |
| Self-playing testers | same casts; rule and coverage line renamed |

## Not changed

What each ability does, its cooldown and its look. Spells, the style tree, weapon tiers, the Armoury plan.
