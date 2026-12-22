# Starting the friends' beta, step by step

Do these in order. Each step says who does it. `<sha>` is the commit chosen as the beta in step 4. The check tool,
`python tools/beta_check.py`, is run from the repo folder on Jay's PC.

## A. Before the day

1. **Jay: the wipe date and the play hours.** Someone writes them into `server/data-spirebound/lib/spirebound/beta.lua`
   (`SpireBeta.WIPE_DATE`, `SpireBeta.PLAY_HOURS`), then commits and pushes. Friends read the date at every login, and the
   hours on the website and the download page.
2. **Jay: his own new password.** On the website, account security (`http://localhost:8080/security`), choose
   "new password". The password written in the repo for testing must stop working. The check fails until it does.
3. **The friend package and the invite (BT2).** Rebuild them from the beta client, and send nothing yet.

## B. Choosing the beta (the lead, about 20 minutes)

4. **Pick the commit:** the newest commit on main after step 1. That is `<sha>`.
5. **Check it:** `python tools/beta_check.py --commit <sha> --write`. Only three rows may be red at this point: the start
   mode, the test accounts locked, and the running live server. Steps 7 to 9 turn them green. Anything else that is red
   gets fixed with a new commit, and then step 5 is run again on that commit.

## C. The beta restart (the lead)

6. **Nobody busy:** nobody is logged in, no night run is going or planned for the weekend, and
   `python tools/board.py can-restart-live` says yes.
7. **The start mode:** `python tools/beta_check.py --start-mode beta --commit <sha>`. From now on every start builds
   exactly `<sha>`, never the working folder, which other sessions keep editing. That includes Restart-Server,
   Start-Spirebound and the night watch's restart after a crash. Every start also runs with the test commands off and the
   beta switch on. A start with the test commands on is refused.
8. **Lock the test accounts:** `python tools/beta_check.py --lock-test-accounts`. Only the test accounts are locked, never
   Jay's account or a friend's.
9. **Restart:** `windows\Restart-Server.ps1`. It backs up the world first.
10. **Proof:** `python tools/beta_check.py --commit <sha> --no-copy`. Every row must be PASS, including "The running live
    server is the beta". Then Jay logs in with his own character and reads the beta welcome line.

## D. Opening the doors (Jay)

11. Run `windows\Open-Friend-Access.bat` (Tailscale), then `windows\Share-Client.bat`, then send the invite.

## During the weekend

- Nobody changes the live server. Sessions may keep working in the folder: the server only ever builds `<sha>`.
- No night runs and no autopilot on the live server. The test accounts are locked anyway.
- Each evening: `python tools/beta_reports.py` copies the friends' `!report`s into the records (BT4).
- If the server breaks: `windows\Restart-Server.ps1` (it still builds `<sha>`). To go back to a backup, see
  `docs/playtests/beta/weekend-sheet.md`.

## After the weekend

12. Say `/season end` in the game, then stop the server and wipe it, as `docs/playtests/beta/weekend-sheet.md` says. The
    wipe now also clears the town project and the Floor 2 house sale announcement.
13. `python tools/beta_check.py --start-mode dev`, then `python tools/beta_check.py --unlock-test-accounts`, then
    `windows\Restart-Server.ps1`. The server is Jay's dev server again, built from the working folder.
