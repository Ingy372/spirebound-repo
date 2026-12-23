# The First Fall Trophy (Q191 option A): design note and test plan

Status: **not built.** Written 2026-12-23 so it can be built the hour Jay answers Q191 with A (or A and B). If he picks
B or C, or something else, this note is dropped. Roadmap FB20. Claude's calls throughout (Jay can veto).

## What the player gets

Everyone credited with a floor boss's first fall (the same list `F.grant` already receives: `F.trace.credit`) gets one
**First Fall Trophy** of that boss:

- It goes to their **store inbox** (where the Chronicle Cup goes; `player:getStoreInbox()`, falling back to the
  backpack), with the line: "A trophy of the Axe-Lord of the Stair waits for your house: you were there at its first
  fall."
- Anyone who looks at it reads the engraving (`ITEM_ATTRIBUTE_DESCRIPTION`, as the Last Blow Shard does):
  "The Axe-Lord of the Stair, felled at its first fall on 23 Dec 2026 by Ana, Bo, Cyr and 9 others. This one is Ana's."
  Up to 8 names are written out, then "and N others" (a look line has to stay readable); the full list stays on the
  stone (B) and in the kv record.
- **Bound to its owner, but it lives in a house:** it can be put on any tile of a house its owner owns or rents, or is
  listed in as a guest (the house's own rules for who may move things still apply), and in the owner's own bags, depot
  and inbox. It cannot be traded, put on the street, given to another player, or put in someone else's container. The
  same EventCallback shape as the shard (`SpireFirstKillBound`), with one more allowed place: a house tile where
  `Tile:getHouse()` is a house the mover may use. If the owner loses the house, Canary moves its items to the depot as
  for any item, so the trophy is never lost.
- One per boss per character. It gives no stats and no light; it is a keepsake.
- **Not the same as the boss's own house trophy drop:** DESIGN.md (Rewards worth keeping on Floor 1) already has the
  Gate Hound and the Axe-Lord drop a house trophy with a line of story and an aura, as ordinary loot for whoever loots
  him, on any kill. The First Fall Trophy is a different item: only for the first fall, one for every credited fighter,
  engraved with the date and names, bound. Its name and look must not be mistaken for the drop (a different placeholder
  item, and "First Fall" in the name).
- **Look:** a Tibia trophy item until our own icon is drawn (the item stays Tibia's look; only its name and engraving are
  ours, as the Chronicle Cup does, through `tools/gen_gear.py` renames). Our own icon goes into `ART_REQUESTS.md` as one
  trophy per floor boss, drawn to `art/ITEM_RULES.md` (not a look-alike of any Tibia trophy). Until it exists every boss
  shares one placeholder look; the engraving says which boss.

## Where it fits in the code

- `scripts/spirebound/first_kill.lua`: `F.grant(floor, credit)` gains `giveTrophy(name, floor, bossName, date, credit)`
  for each credited name. Online now: straight into the store inbox. Offline: a pending kv entry
  (`spirebound-firstfall-pending`, like `PENDING_KV` for the shard) given at the next login, with the same text.
- The trophy's item id and per-boss names live in one table in `first_kill.lua` (`F.TROPHY`, `F.trophyName(floor)`);
  `isTrophy(item)` checks the id and a custom attribute holding the floor (so a plain Tibia trophy bought elsewhere is not
  bound).
- **Old first falls:** Floors 1 and 2's bosses may already have fallen on the live server. On boot, a one-off pass reads
  the saved credit lists (`spirebound-floors` kv) and queues a pending trophy for every credited name that has none
  (a kv flag per character and floor stops a second copy).
- B (the Roll of First Falls), if Jay adds it: a stone beside the Monument with the same text dialog as `monument.lua`,
  listing per floor the boss, the date, the fight's length (if the floor record does not keep it yet, the grant starts saving it) and every credited name; the website's
  floor page reads the same kv record. Built after A, as a separate step.

## Words (all need Portuguese and Spanish lines: `tools/i18n_commands.py sweep`, `tools/i18n_windows.py sweep`)

- the inbox line (above), the "while you were away" login line, the engraving, and the refusals: "The trophy is bound to
  you. It can stand only in a house you may use, or stay in your own things." and "... It cannot be traded."
- The item name: "First Fall Trophy" (no SAO or CipSoft name; `tools/check_names.py`).

## Test plan

1. **In-game tests** (`scripts/spirebound/tests/test_first_kill.lua`, run by the boot test):
   - `F.grant(9, {"Nobody Online Here"})` queues one pending trophy and no second on a second grant;
   - the engraving for 3 names, 8 names and 12 names (the "and 4 others" form) and the owner's name;
   - `F.moveAllowed`-style rule for the trophy: own bags yes, own depot yes, a house tile the mover may use yes, a house tile
     of a stranger's house no, the street no, another player's bag no;
   - `isTrophy` is false for the same Tibia item without the floor attribute;
   - the old-first-falls pass gives a pending trophy to a credited name with none, and nothing to one who has it.
2. **Played check on a test copy** (`tools/ai4_review.py`, the FK cases, which already kill a floor boss with a credited
   party of two): after the kill each credited character has one First Fall Trophy in its store inbox with the right
   engraving (`/fk read` gains `trophy=` and its text); one puts it on a tile of its own test house (allowed), tries the
   street outside (refused, still in hand), tries a trade with the other (refused); relog: still there. An offline credited
   character gets it at login.
3. **Testers:** add the coverage line in `tools/nightrun/coverage.json` (first_kill.lua: the trophy and its binding) and,
   since the night testers own no houses, a tester rule that leaves the trophy in the inbox and never tries to sell or
   drop it (a bound item they tried to sell would be a false finding); `python tools/nightrun/night.py selftest`.
4. **Checks before the commit:** boot test, `check_names.py`, `check_records.py`, `check_i18n.py` and both sweeps,
   `night.py selftest`.
5. **Seen in the client** once (when a client may be opened): the trophy in the inbox, its look line, and standing in a
   house. A screenshot goes on the approvals page as an FYI with the placeholder look named as a placeholder.

## Rough size

About half a day: the grant and pending code and the binding rule (an hour each), the old-first-falls pass, the tests,
the played check and the words. No art blocks it; the icon follows on the art list.
