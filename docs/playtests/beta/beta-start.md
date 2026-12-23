# Starting the friends' beta, step by step

Do these in order, top to bottom. Each step says who does it, about how long it takes and what you should see. Every
command is run from the repo folder on Jay's PC. `<sha>` is the commit picked in step 4: write it down there and paste it
wherever it appears below.

The whole page was played through on a scratch copy on 2026-12-22 (`python tools/beta_rehearse.py`, results in
`docs/playtests/beta/rehearsal.md`). All 15 steps passed in 15 minutes. That run included two made-up friends signing up
and a crash restart. The times below come from that run.

## A. Before the day (Jay, a few minutes)

1. **The wipe date and the play hours.** Jay says them. A session writes them into
   `server/data-spirebound/lib/spirebound/beta.lua` (`SpireBeta.WIPE_DATE = "Monday 5 January"`,
   `SpireBeta.PLAY_HOURS = "Friday 6 pm to Sunday 11 pm"`), then commits and pushes. Friends read the date at every login.
   They read the hours on the website and the download page.
2. **Jay's own new password.** On the website's account page (`http://localhost:8080/security`), Jay chooses "new
   password". After that, the password written in the repo for testing must stop working (the check fails until it
   does). The password is his alone: nobody else types it or writes it down.
3. **The friend package and the invite (BT2).** Rebuild them from the beta client. Send nothing yet.

## B. Choosing the beta (the lead, about 10 minutes)

4. **Pick the commit:** the newest commit on main after step 1, from `git log --oneline -1`. That is `<sha>`.
5. **Check it** (about 7 minutes, because it builds and boots a copy):
   `python tools/beta_check.py --commit <sha> --write`.
   Four rows may be red at this point, and only these four:
   - the start mode;
   - the test accounts locked;
   - the running live server is the beta;
   - the beta switch comes on.

   Steps 7 to 9 turn them green. Anything else red is fixed with a new commit. Then go back to step 4 with that commit.

## C. The beta restart (the lead, about 2 minutes)

6. **Nobody busy:** nobody is logged in, no night run is going or planned for the weekend, and
   `python tools/board.py can-restart-live` says yes.
7. **The start mode** (a few seconds): `python tools/beta_check.py --start-mode beta --commit <sha>`.
   You should see: "start mode: beta, commit <sha>: every start from now on builds exactly that commit, with the test
   commands off and the beta switch on". From now on every start builds exactly `<sha>`, never the working folder (other
   sessions keep editing that). This covers Restart-Server, Start-Spirebound and the night watch's restart after a crash.
8. **Lock the test accounts** (a few seconds): `python tools/beta_check.py --lock-test-accounts`. It locks only the test
   accounts (the rehearsal locked 6), never Jay's account or a friend's. A locked one is refused at login with "beta: test
   account locked".
9. **Restart** (about 1 minute): `windows\Restart-Server.ps1`. It backs up the world first.
   Each start writes one line to `.local\beta\starts.log`. The last line should read `... beta <sha> SPIRE_DEV=0
   SPIRE_BETA=1`. That line is the proof of what the server was built from.
10. **Proof** (a few seconds): `python tools/beta_check.py --commit <sha> --no-copy`. Every row must be PASS, including
    "The running live server is the beta". Then Jay logs in with his own character. The first thing he hears is "Welcome
    to the Spirebound beta! Everything here is wiped on <the date> ...".

## D. Opening the doors (Jay)

11. Run `windows\Open-Friend-Access.bat` (Tailscale), then `windows\Share-Client.bat`, then send the invite.

## What a friend's first twenty minutes look like (checked in the rehearsal)

Each of these was done by a made-up friend on the scratch copy, and all of them worked:

- They sign up on the website (account, e-mail, password, first character), and can make a second character on the
  "new character" page.
- The website's login gives the client the friend's characters and the beta's game port.
- They hear the welcome line with the wipe date at every login.
- `!rules` opens "Spirebound rules, in short".
- `!report bug, ...` thanks them, gives the report a number, and lands in the records.
- `!shop` says the shop opens at launch, and the store window stays shut.
- A death on a hunting ground counts, and they can log in again after it. The training grounds right outside town keep a
  newcomer safe.
- Banker Tolliver greets them and tells them their balance.
- Another player cannot hurt a new character. In the rehearsal a seasoned level-80 player tried four times: in the
  Estates (town), while she was level 1, at level 50 in her first two hours, and at level 50 across the level range.
  She took nothing each time, and he read why in plain words ("You can't fight in town.", "Players below level 20 are
  protected ...", "That player is a new climber, protected for their first 2 hours of play.", "That player is far
  below your level ...").
- After a crash, the night watch brought the server back in about 65 seconds, built from the same `<sha>`, and both
  friends got back in.

## During the weekend

- Nobody changes the live server. Sessions may keep working in the folder: the server only ever builds `<sha>`.
- No night runs and no autopilot on the live server. The test accounts are locked anyway.
- Each evening: `python tools/beta_reports.py` copies the friends' `!report`s into the records (BT4). It shows each report
  as open, answered or closed.
- Answering a report in the game: `/reports` lists the open ones. `/reports answer <number>, <text>` sends the answer to
  the player, at once or at their next login. `/reports close <number>` closes it. The ban ladder is in `docs/RULES.md`:
  `/ban <name>, <1d | 7d | 30d | permanent>, <reason>` and `/unban <name>`. `/gms` lists everyone who holds GM rights.
  Every ban, unban, answer and close goes in the GM log.
- A friend who loses their password: the lost-password page (`/forgot`) writes the mail with the link into
  `.local\mail\` on Jay's PC, because no mail service is switched on yet. Jay can send the friend that link (it works
  once, for an hour), with `localhost:8080` in it changed to the address the friends use for the website.
- If the server crashes, the night watch restarts it on its own within about a minute, on the same `<sha>`. If it does
  not come back, run `windows\Restart-Server.ps1` (it still builds `<sha>`). To go back to a backup, see
  `docs/playtests/beta/weekend-sheet.md`.

## After the weekend (the lead)

12. Say `/season end` in the game, then stop the server and wipe it, as `docs/playtests/beta/weekend-sheet.md` says. The
    wipe also clears the town project and the Floor 2 house sale announcement.
13. `python tools/beta_check.py --start-mode dev`, then `python tools/beta_check.py --unlock-test-accounts`, then
    `windows\Restart-Server.ps1`. The server is Jay's dev server again, built from the working folder.

## Rehearsing again

`python tools/beta_rehearse.py --commit <any commit>` plays this whole page on a scratch copy in about 15 minutes. It
uses ports 7971 and 7972, the website on 8980 and its own database, and never touches the live or night server. It
rewrites `docs/playtests/beta/rehearsal.md`. `--keep` leaves the copy running, `--play-again` replays only the friends'
part on it, and `--clean` removes it.
