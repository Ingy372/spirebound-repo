# Sword skills (shelved 2026-12-11)

Jay, after seeing all 51 in the game (`docs/playtests/2026-12-11-sword-skills-tour.md`):

> "visually that was very disappointing ... it was either a single strike, wave, beam, or a sweep all around the
> character. nothing special at all from the spells tibia uses. i was drawn to it because of the combo idea and it
> being paired with spells too. but i think its just an extra system to keep track of. we might bring it back later
> and let players vote on it. but i am not a fan and think all focus should be put into spells instead."

So they are out of the game, and everything is kept here so they can come back in about a day if players vote for
them. Design of the shelving: `docs/superpowers/specs/2026-12-11-sword-skills-shelved-design.md` (roadmap SK1, SK2).
The last commit with sword skills in the game is `6596575a` (`git show 6596575a:<path>` gives any file as it was).

## What sword skills were

- 51 instant abilities with no mana cost, spell ids 241 to 291: six per weapon family (sword, axe, club, bow, crossbow,
  spear, wand, rod: three from level 1, then one each at levels 60, 100 and 150) and the Twin Fang's three.
- The combo rule: an Opener, then a Link, then a Finisher within 4 seconds made the Finisher hit 30% harder and the
  character say "COMBO!". Each skill had its own cooldown; all shared a 1 second cooldown in the "attack" group.
- A bar of up to six buttons in the client for the weapon in the hand (Ctrl+1..6, Shift+1..6 with chat off).

## What is in this folder

| Here | Was at | What it is |
|---|---|---|
| `server/lib_sword_skills.lua` | `server/data-spirebound/lib/spirebound/sword_skills.lua` | The table of all skills (strength, cooldown, area, level) and the pure rules (combo steps, which skills a weapon gives) |
| `server/script_sword_skills.lua` | `server/data-spirebound/scripts/spirebound/sword_skills.lua` | Turns each entry into a spell, the damage formulas, the combo tracking, the Twin Fang's skills |
| `server/gm_showskills.lua` | `server/data-spirebound/scripts/spirebound/gm_showskills.lua` | `/showskills`, the gamemaster tour of every skill |
| `server/test_sword_skills.lua` | `server/data-spirebound/scripts/spirebound/tests/test_sword_skills.lua` | Their in-game tests |
| `before/server/` | several | The Twin Fang script and its tests, and both `client_link.lua` files, as they were with sword skills (the trial at sword skill 80, the three Twin Fang abilities, the skill list sent to the client) |
| `before/client/spirebound.lua` | `client/modules/game_spirebound/spirebound.lua` | The client module with the skill bar, its buttons, key bindings and cooldown display |

Not copied, because git keeps them: the testers' hands (`client/modules/game_autopilot/hands.lua` and `autopilot.lua`
read the bar and chose skills), the wiki's sword-skills page and beginner guide (`tools/gen_wiki.py`,
`tools/wiki_systems.py`), the website's Vocations and how-to-play pages (`tools/gen_site.py`), the spellbook rows
(`tools/gen_spellbook.py`), the Journal line (`lib/spirebound/journal.lua`), the Registrar's and Guide Pell's lines
(`npc/registrar.lua`, `npc/guide_pell.lua`, `tools/i18n_npc.py`), the yard sign (`maps/layout_floor1.py`), the daily
goal "Land 25 combos" (`lib/spirebound/season_path.lua`, track `combo`) and `/pilot fightkit`'s skill list
(`scripts/spirebound/dev_pilot.lua`). All of them are in the one commit that shelved the skills: `git show` it and
reverse the parts wanted.

## How to bring them back

1. Move the four `server/` files back to where they were, and load the library again in
   `server/data-spirebound/lib/lib.lua` (a `dofile` line for `sword_skills.lua` before `twin_fang.lua`).
2. Put back the skill list in both `client_link.lua` files (`SpireClient.skillList`, the `skills` message in
   `sendAll`, the resend when the weapon family changes) and the bar in the client module, from `before/`.
3. **Take the fold out, or the classes hit too hard.** When the skills left, the damage they dealt was folded into
   weapon hits and attack spells: `lib/spirebound/fold.lua` and `fold_data.lua`, written by the FOLD section of
   `tools/balance.py` and applied in `SpireProgress.onDealt`; and Vanguards' and Rangers' attack spells give a quarter
   of their mana back (`SpireFold.manaBack`, called in `scripts/spirebound/spells.lua`). Bringing the skills back
   means emptying both (remove the two `dofile` lines for the fold in `lib.lua`: every call is guarded) and
   measuring again:
   `python tools/nightrun/night.py measure <label>` then `night.py measure compare before <label>`. The measurement
   with skills in the game is `docs/playtests/measure/before.md`.
4. Decide again what leans on them: the Twin Fang's three abilities (it now gives the off-hand strike only, and its
   trial counts 1,000 monsters killed with a sword in hand: `lib/spirebound/twin_fang.lua`), the daily goal, the
   ascended weapon's reward (now a small attack speed bonus, roadmap WA6), and roadmap QA22 (the fourth skill at
   level 30, on hold).
5. Put the player-facing words back (list above), regenerate (`tools/gen_i18n.py`, `tools/gen_spellbook.py`,
   `tools/gen_wiki.py`, `tools/gen_site.py`, `tools/mapgen.py`) and give the testers their hands back
   (`tools/nightrun/coverage.json` and `night.py selftest`).

Old saved data is harmless: a character's combo counts sat in the season goals (track `combo`), which nothing reads
now. Spell ids 241 to 291 are left free for them.
