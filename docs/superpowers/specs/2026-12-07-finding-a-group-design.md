# Finding a group: the Company Board (Floor 1 review gap 3)

2026-12-07. Claude's design (Jay can veto any of it). The climb needs groups (the Gate Hound 3+, the Stair Key's
Stonehorn Ram a party of 4, the Axe-Lord 4 to 6, the Lost Patrol 4, eight party caves 2 to 4, the Old
Watchtower 4 to 8), and until now the only help was `!lfg`, which only lists you for guild leaders. Floor 1 only.

## What a player sees
- **The Company Board.** One list of who is looking for what, opened by using the notice board at the Stair Camp, by
  `!company`, or from the Journal. Each row: the content, the leader's name, level and path, how many are in their
  company out of how many the content needs, and a short note.
- **Listing yourself.** "List me" asks two things from fixed choices: the content, then a note. No free text, so
  nothing needs moderating. Notes: any path welcome; need a healer; need a front line; need more damage; I can heal;
  I can hold the front; first time, go easy; we know the fight.
- **Joining, one click.** "Join" on a row: the listed climber's company (made on the spot with them as leader if they
  had none) invites you through the game's own party invite and you are taken in, as if you had accepted. Shared
  experience works as in any party. The leader can remove anyone, as in any party.
- **Entries end by themselves:** when the leader logs out, joins someone else's party, unlists, the company reaches the
  content's full size, or after two hours. A member who joins through the board is not listed separately.
- **The Arbiter notices.** When a listed company plus the climbers listed alone for the same content reach the number
  it needs, the Arbiter tells Floor 1 climbers of a fitting level, in its own voice: "Three stand ready for the Gate
  Hound; a fourth would not be turned away. (!company)". At most once per content every 15 minutes.
- **The people point to it.** Captain Dorrow (the Lost Patrol), Hunter Brannoch (the Stair Key), Archivist Maren (the
  Axe-Lord) and Guildwarden Sela answer "group"/"party" with the board. The Journal's "Bring a group" says how many are
  looking now. The Hearthgate notice board's text names the board until a Company Board of its own stands there
  (map request in the shared notes).

## Fairness and limits
- No rewards for listing, no cross-floor anything.
- The same kind of cooldown as chat: one listing change every 10 seconds, one join every 3 seconds, at most 6 listing
  changes in 10 minutes.
- A climber below the content's level can list or join; the row shows levels and the leader decides (the game never
  forbids a low-level helper).
- Gamemasters are never listed.

## Pieces
- `lib/spirebound/company.lua` (SpireCompany): the content list (levels and sizes read from SpireFacts and the climb
  steps where they exist), the entries, list/unlist/join, expiry, the Arbiter's count line.
- `scripts/spirebound/company.lua`: the window (ModalWindow), `!company`, the Stair Camp board, the 5-second expiry
  pass and the Arbiter's notice, logout cleanup.
- Tests: `scripts/spirebound/tests/test_company.lua` (listing, notes from the fixed list, cooldowns, join through the
  party path, expiry on party, logout and fullness, the Arbiter's line and its quiet time).
- Secret places (the oath room) are never on the board's list: secrets stay secret.
