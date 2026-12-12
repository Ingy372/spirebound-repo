# Sword skills are shelved (design, 2026-12-11)

Jay's verdict, 2026-12-11, after watching all 51 in game with `/showskills`: "visually that was very disappointing ... it was either a single strike, wave, beam, or a sweep all around the character. nothing special at all from the spells tibia uses. i was drawn to it because of the combo idea and it being paired with spells too. but i think its just an extra system to keep track of. we might bring it back later and let players vote on it. but i am not a fan and think all focus should be put into spells instead."

How he got there the same day: first "i think we should remove them", then "just swap the name from sword skills back to spells", then "before we do any moving or re-arranging of it. i need to see everything in game", then the verdict above. **The verdict stands: sword skills come out of the game; spells get the attention.**

## What goes from the game

- The six-button sword-skill bar (Ctrl+1 to 6) and its combo counter in the client.
- All 51 abilities (six per weapon kind for eight kinds, and the three Twin Fang ones) and the combo rule.
- Every mention a player can read: the Journal, Guide Pell, the starter letter, the wiki's sword-skills page, the beginner guide, the website's Vocations and how-to-play pages, the daily task "land 25 combos", the Portuguese and Spanish lines.
- The gamemaster's `/showskills` tour.

## Shelved, not destroyed

Jay: "we might bring it back later and let players vote on it." The data and scripts move to `legacy/sword_skills/` with a short note on how they were wired (server data, the spell script, the client bar, the tests), so a later session can bring them back in a day. Nothing of them loads in the game.

## What must not get worse

Today most of a Vanguard's and a Ranger's damage comes from sword skills, and they cost no mana. Taking them out with nothing else changed would make both classes far weaker.

- **The rule:** each class at each level kills as fast as it does today. The lost damage is folded into the ordinary weapon hit for every class and into the class's own attack spells. `tools/balance.py` owns the numbers; `balance.py --check` and tester runs before and after (kills per hour and deaths, four classes, three Floor 1 grounds) are the proof.
- Mana: a Vanguard or Ranger who now leans more on spells must not run dry where a sword-skill user did not. The generator checks mana per hour with the damage.
- No new spells are added in this task. Making spells better to look at is its own piece of work (below).

## Things that leaned on sword skills

| Thing | Today | After |
|---|---|---|
| Twin Fang trial (Floor 8, Vanguards, three per season) | needs 1,000 finished combos; gives an off-hand strike and 3 skills | needs sword skill 80 and 1,000 monsters killed with a sword in hand; gives the off-hand strike only |
| Weapon ascension reward | combo window +1 s | a small attack speed bonus with that weapon |
| Daily task "land 25 combos" | counts combos | "kill 60 monsters" (same points) |
| Self-playing testers | use the bar | weapon and spells only; coverage line updated |
| Armoury plan, section 4.4 ("a Vanguard's sword skills work with all three") | | that line goes; weapon kinds differ by attack, defence, speed and element only |

## Next, as its own task: spells worth watching

Jay's complaint was the look: a strike, a wave, a beam, a sweep. He wants the focus on spells. After this removal, a review of every class's spells for the same fault (which ones look like Tibia's own, which have a shape, timing or effect of their own), with a list of the ones to rework, goes to Jay before anything is changed (roadmap SP1).

## Not changed

Spells themselves, the style tree, weapon tiers, quality, familiarity, awakening, the Armoury plan (apart from the one line above).
