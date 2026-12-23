# The beta dress rehearsal of a832080b

`python tools/beta_rehearse.py`, 2026-12-22 20:47: every step of `docs/playtests/beta/beta-start.md` on a scratch copy (ports 7971/7972, website 8980, database spirebound_rehearse; never the live or night server), then two friends' first twenty minutes and a crash restart. The wipe date and play hours were made up.

**15 of 15 steps passed, 15 minutes in all.**

| Step | What | Minutes | Result |
|---|---|---|---|
| 0 | a scratch copy stands in for Jay's PC | 0.9 | PASS: a scratch copy of a832080b as Jay's folder |
| 0b | it runs as today's dev server | 0.1 | PASS: the scratch copy runs as Jay's dev server today does (test commands on); god deleted, two test accounts added |
| 1 | the wipe date and play hours in a commit | 0.0 | PASS: beta commit 05b7b8f4 = a832080b + wipe date and play hours (made up) |
| 2 | Jay's new password (on the website) | 0.0 | PASS: done inside the play step on the website's security page, before the beta check (see step 2 there) |
| play-1 | the website and the GM password (first part of the play) | 0.0 | PASS: PASSWORD changed |
| 5 | the beta check on the chosen commit | 5.1 | PASS: 4 red rows, all expected before the restart |
| 7 | the start mode | 0.0 | PASS: start mode: beta, commit 05b7b8f4: every start from now on builds exactly that commit, with the test commands off and the beta switch on |
| 8 | lock the test accounts | 0.0 | PASS: test accounts locked on the live database: 6 |
| 9 | the restart | 1.1 | PASS: stopped, backed up, started from 05b7b8f4 with the test commands off |
| 10 | the proof | 0.0 | PASS: every row PASS |
| 10b | a locked test account cannot get in | 0.0 | PASS: LOCKED-OUT ['Pilot Rehearse: refused: Your account has been banned until 2027-12-23 01:38:32.000000000 by Jay.\n\nReason specified:\nbeta: test account locked'] |
| play | two friends' first twenty minutes | 6.2 | PASS: all 24 things a friend does worked |
| crash | a crash restart comes back on the same commit | 1.2 | PASS: the night watch brought it back in 74 s, built from 05b7b8f4 again |
| crash-b | the friends log in again after it | 0.4 | PASS: RELOGIN ok |
| 13 | after the weekend: dev mode and unlock | 0.0 | PASS: back to dev mode, test accounts unlocked |
