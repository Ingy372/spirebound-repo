# The approvals page (roadmap TB2, first part)

2026-12-07. Claude's design; Jay can veto any of it. The photo booth (the second half of TB2) is not part of this and stays open on the roadmap.

## The problem
Jay's decisions are spread over `QUESTIONS.md`, `ART_FOR_JAY/`, `.local/review/` and `.local/map_review_*`. He follows from his phone. He needs one page that shows everything waiting on him, with the pictures large, the one question being asked and Claude's recommendation.

## What it is
- **One tool, `tools/approvals.py`**, with five commands: `build`, `add`, `answer`, `serve`, `selftest`.
- **One page, `.local/approvals/index.html`**, self-contained (styles and script inline, pictures in `.local/approvals/img/` next to it). It is local only, because comparison pictures may show Tibia sprites. It is built from the project's files every time, never from memory.
- **Approval items** are small JSON files in `approvals/items/<id>.json` (in git, text only). Pictures are referenced by path (often under `.local/`) and copied into `.local/approvals/img/` at build time, so a picture under `.local/` never reaches git.

## What the page shows
Three groups, newest first inside each:
1. **Needs a decision:** open approval items, every open question in `QUESTIONS.md` (title, the question text, Claude's recommendation, what is assumed meanwhile, any earlier reply), and every unfinished roadmap task marked 🧑.
2. **For your information:** items that ask nothing (for example before/after map pictures).
3. **Answered:** answered approval items with Jay's words. Answered questions stay in `QUESTIONS.md` (the page would get long); the page links nothing outside itself.

Each item card: the title, the kind (art, map, design), the date, its pictures large (tap to open full size, pinch to zoom; animated GIFs play), old beside new when both are given (side by side on a wide screen, stacked on a phone), the question, the recommendation, and **"To answer, say:"** with a short line Jay can say or type to Claude, e.g. `Q122: yes` or `approve ranger-walk` / `ranger-walk: <your words>`.

A missing picture is shown as a grey box saying which file is missing, and `build` prints a warning; it never crashes.

## Answers
The page is read-only. Jay answers by telling Claude; the lead session records it with one command:
- `python tools/approvals.py answer ranger-walk "looks good"` writes the answer and date into the item, which moves to Answered.
- `python tools/approvals.py answer Q122 "yes"` fills in `Jay's answer (date): "yes"` in `QUESTIONS.md`, removes any "Still open" line, and moves the question to the top of the Answered list, in the format `tools/check_records.py` expects.

## Adding an item
`python tools/approvals.py add --title "The Ranger's new walk" --kind art --ask "..." --recommend "..." --old a.gif --new b.gif --picture c.png [--fyi] [--id ranger-walk]`.
The id is made from the title unless given. Rules for every session (written into `CLAUDE.md`): anything that needs Jay's eye becomes an approvals item, and the page is rebuilt before the session reports.

## Serving it
`python tools/approvals.py serve` serves the page on port 8095 on this PC only (127.0.0.1).
The Tailscale network is **not** used by default: friends are shared onto this PC through Tailscale, so anything listening on the Tailscale address is reachable by them, and the page holds Tibia comparison pictures and private business questions. `serve --tailscale` adds the PC's Tailscale address (found the same way `tools/tailscale_relay.py` does), but then the page is only served under a secret address (`/k/<random key>/`, the key kept in `.local/approvals/key.txt`), printed in the window, so a friend who finds the port sees nothing. `tools/login_server.py` is not changed.

## Safety
- The page is only ever written under `.local/`. The tool refuses any output folder inside `website/public/`, and refuses to copy any file under `.local/artref` or with `ref_` in its name into `website/public/` (checked in the self-test).
- Item files hold text and paths only; no pictures are committed by this tool.

## Self-test
`python tools/approvals.py selftest` builds from a small fixture (two items, a fixture `QUESTIONS.md` and roadmap), checks that a missing picture is reported and not fatal, answers a question on a fixture copy and checks `check_records` finds 0 errors, round-trips an item answer, and checks the `website/public` guard.
