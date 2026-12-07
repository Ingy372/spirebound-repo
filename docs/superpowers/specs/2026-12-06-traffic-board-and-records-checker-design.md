# The traffic board and the records checker (2026-12-06)

Status: asked for and approved by Jay, 2026-12-06 (to "Want me to design the traffic board and records checker
together and hand them to Opus?": "Yes please"). Roadmap Step 4h, tasks TB1 and RC1.

## 1. Why (what went wrong on 2026-12-06)

Up to seven sessions worked in one folder that day.
- The map plan was half-edited by one session when another needed to draw the map. The workaround (a temporary copy
  with a link to `.local`) ended with the installed game client, the Arbiter's saved reports and old logs deleted.
- Jay's server was restarted by one session while another's map edits were unfinished, so it loaded a part-built map.
- Two sessions each wrote a "Q136"; new roadmap tasks were named PT1 to PT5 although those names were already used.
- Three questions Jay had answered weeks before were still in the open list, and were reported to him as open.

None of these is a hard problem. Each is a missing habit that a small tool can enforce.

## 2. Goals, non-goals, anti-goals

**Goals**
- Every session can see who is working on what, and is told before it collides.
- One safe way to look at "the project as of the last save" while someone else is mid-edit.
- Numbers for questions and tasks are handed out once.
- What Claude tells Jay about open questions and tasks is always true.

**Non-goals**
- Locking files for real. The board is a sign-in sheet; sessions are told to respect it, and the commit step warns.
- Managing the sessions themselves (starting, stopping): the app does that.
- Anything Jay has to operate.

**Anti-goals**
- A dead session's claim blocks everyone for ever.
- The checker cries wolf so often that sessions learn to skip it.
- Any command that creates a link or junction, or deletes a folder without looking inside it first.

## 3. Approaches considered

- **A. A rule in CLAUDE.md only** ("check with the others first"). Free, but sessions cannot see each other, so the
  rule cannot be followed.
- **B. Give every session its own copy of the repo.** Removes file collisions, but the game client, the test
  servers and Jay's live server are single things on one PC, and those were the real collisions. Merging map and
  generated files afterwards is its own risk.
- **C. A shared sign-in sheet plus a safe snapshot plus number hand-out (chosen),** with a records checker run
  before every commit.

## 4. The traffic board: `tools/board.py`

The sheet is one small file beside the repository's own data (`<git common dir>/spire_board.json`), so every session
and every worktree sees the same one and it is never committed. Updates take a short lock so two sessions cannot
write at once.

**Commands**
- `board.py join "<what I am doing>"`: signs the session in and prints its short name and everyone else's claims.
  Every session runs it first (new line in `CLAUDE.md`).
- `board.py claim <thing>...`: things are file patterns (`maps/**`, `art/pipeline/pixelize.py`) or the PC's single
  things by name: `live-server`, `test-server` (`/root/sbtest`), `night-server` (`/root/sbnight`), `client`
  (a game client window), `map-build` (the generated map and its data files), `art-render:<name>`.
  A claim that overlaps someone else's is refused and says who has it and since when. `--force "<reason>"` overrides
  and records the reason.
- `board.py release [<thing>...]` and `board.py leave`.
- `board.py status`: everyone, their claims, and how long since each was last heard from.
- `board.py check <file>...`: says whether any of these files is claimed by someone else (used by the commit step).
- **Claims do not last for ever.** Any board command renews a session's claims; a claim not renewed for 3 hours is
  shown as "stale" and no longer blocks, and after 24 hours it is removed.
- `board.py next question` and `board.py next task <PREFIX>`: looks at `QUESTIONS.md`, `ROADMAP.md`,
  `ROADMAP_DONE.md` and the numbers already handed out today, and reserves the next free one.
- `board.py can-restart-live`: answers yes only if nobody is logged in to the live server, nobody holds
  `live-server`, and nobody holds `map-build` (so a half-built map is never loaded). Says why when it is no.
  `windows\Restart-Server.ps1` and the session rules call it first.
- `board.py snapshot <command...>`: runs a read-only command (for example the map renderer) against the last
  commit instead of the working files. It exports the commit to a fresh folder **by copying**, points the tools at
  the real client files through an environment variable (`SPIRE_LOCAL`, which `tools/spriteview.py` and
  `tools/maprender.py` learn to honour), runs the command, and removes only the folder it created. It never
  creates a link or junction.
- `board.py safe-remove <folder>`: the only way a session deletes a folder it did not just create. It refuses if the
  folder is, contains, or sits beside a link or junction, if it is inside `.local`, `backups` or the repository
  itself (unless it is a registered temporary folder), or if it holds more than a set number of files without
  `--yes-i-looked`. It lists what it will remove first.

**In use**
- The commit step warns when a staged file is claimed by another session.
- A session that finishes releases its claims; one that crashes simply goes stale.

## 5. The records checker: `tools/check_records.py`

Run with the name check before every commit (new line in `CLAUDE.md` rule 4 and "Names"). Plain-English output, one
line per finding, errors and warnings.

**Errors (must be fixed before committing)**
- A question in the open list that already has an answer, or one in the answered list with none.
- The same question number twice; the same task name twice across `ROADMAP.md` and `ROADMAP_DONE.md` (names already
  doubled before 2026-12-06 are listed once in a small allow-list file and reported as a warning).
- A ticked task still in `ROADMAP.md`, or an unticked one in `ROADMAP_DONE.md`.
- A task or question that points at a question number that does not exist.

**Warnings**
- A task that "waits on" a question which has since been answered ("this may be unblocked"), or is marked on hold
  for something that was dropped.
- A file or folder named in backticks in the roadmap, the questions or `CLAUDE.md`'s file map that does not exist.
- `PROGRESS.md` over 30 KB (rule 4 says to archive).
- A 🧑 task whose "Done when" does not say what Jay has to do.

**Helpers**
- `--fix`: makes the safe corrections itself (moves an answered question to the answered list, keeps its text).
- `--waiting`: prints exactly what is waiting on Jay right now (open questions with their recommendations and 🧑
  tasks), from the files. Claude uses this, never memory, when telling Jay what is open.
- `--selftest`: each rule fails on a planted fault and passes on a clean sample.

## 6. For the builder

- New files: `tools/board.py`, `tools/check_records.py`, the allow-list `tools/records_legacy.json`. Small edits:
  `tools/spriteview.py` and `tools/maprender.py` (read the client files from `SPIRE_LOCAL` when set),
  `windows\Restart-Server.ps1` (ask the board first), `CLAUDE.md` (rules below). Other sessions are working in
  `maps/`, `art/`, `tools/nightrun/` and `client/`: do not touch those.
- Standard library only, Windows Python and WSL Python both (no `tomllib`); paths must work from Git Bash,
  PowerShell and WSL.
- First run of the checker on the real files will find faults. Fix the records (with `--fix` and by hand), list what
  was fixed in `PROGRESS.md`, and only then make it part of the commit routine.
- `CLAUDE.md`: rule 1 gains "run `python tools/board.py join` first and claim what you will change"; rule 4 gains
  "`python tools/check_records.py` must report no errors"; a short "Sharing the folder" paragraph: claim before
  editing, `snapshot` to look at the last commit, `can-restart-live` before any restart, `next question` / `next
  task` for numbers, `safe-remove` for folders, never a link or junction to `.local`.
- Self-tests for both, proven on planted faults. For the board: two processes claiming at once, an overlapping
  claim refused, a stale claim no longer blocking, numbers never handed out twice, `snapshot` rendering a map
  region from the last commit while `maps/floor1_plan.py` is deliberately broken in the working folder,
  `safe-remove` refusing a folder with a junction inside (made in a throwaway folder that points at another
  throwaway folder, never at `.local`), and `can-restart-live` saying no while `map-build` is claimed.

## 7. Build order

- **RC1 The records checker.** Done when: its self-test passes, the real records are clean (0 errors), and the
  rule is in `CLAUDE.md`.
- **TB1 The traffic board.** Done when: its self-test passes including the snapshot and safe-remove cases above,
  `Restart-Server.ps1` asks it first, and the rules are in `CLAUDE.md`.
