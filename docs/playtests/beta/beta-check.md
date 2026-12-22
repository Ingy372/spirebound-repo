# The beta build check (BT1), 2026-12-22 13:22

Commit `10f8a927` (BT1 beta check: the test-account lock names the first gamemaster character as the one who banned (the ban table requires a character; 0 was refused without a word)). Made by `python tools/beta_check.py --write`: the commit's own files, the live database read only, and a test copy of exactly this commit (/root/sbbeta, ports 7871/7872, database spirebound_beta). FAIL = must change before friends log in; DECIDE = works as built, the lead or Jay chooses; WAIT = another task has not landed.

| | Check | What was found |
|---|---|---|
| FAIL | This PC's start mode is beta (test commands off at the next start) | start mode: dev: step 2 of the beta start, `python tools/beta_check.py --start-mode beta` |
| DECIDE | The wipe date friends read at login | SpireBeta.WIPE_DATE = nil: Jay's to give; until then friends read 'when the beta ends' |
| DECIDE | The play hours on the website and download page | SpireBeta.PLAY_HOURS = nil: Jay's to give; until then friends read 'whenever Jay's PC is on' |
| WAIT | The beta switch comes on at the next start (welcome line, 1,200 bar) | SpireBeta.ON = false and the start mode is dev: step 2 of the beta start turns it on (and off again with --start-mode dev) |
| WAIT | The running live server is the beta | not yet (beta switch off, 0 test-only scripts not loaded): the beta restart is step 5 of the beta start |
| PASS | The Spire Shop is off | SpireShop.ENABLED = false |
| PASS | The live start never sets the shop's test coins, the load-test bots or the in-game tests | SPIRE_SHOP_TEST, SPIRE_LOADTEST and SPIRE_TESTS appear in no live start script |
| PASS | The live start has a beta mode that turns the test commands off and refuses SPIRE_DEV=1 | tools/run_server_wsl.sh reads .local/beta/start-mode: 'beta' starts with SPIRE_DEV=0 and SPIRE_BETA=1 (also after the night watch's crash restart) and refuses a start with SPIRE_DEV=1 |
| PASS | The game itself never calls a server with test commands a beta | lib/spirebound/beta.lua turns the beta switch off when SPIRE_DEV=1 (tried for real below) |
| PASS | Every test-only script (23) stops at its top on a server without test switches | all gated |
| PASS | The sign-up page refuses the e-mail addresses the test commands answer to | refused: autopilot@localhost, autopilot7@localhost, loadbot@localhost, loadbot7@localhost |
| PASS | The website and login service listen on this PC only | by default; friends reach it through Tailscale (windows\Open-Friend-Access.bat) |
| PASS | The settings DESIGN.md and Jay's answers fix | authType = "session"; maxPlayersOnlinePerAccount = 2; worldType = "pvp"; rateLoot = 1; autoBank = false; toggleLearnSpells = false; houseRentPeriod = "weekly" (two characters of one account online at once is the design, DESIGN.md 12) |
| PASS | The Stair Camp bar at 1,200 while the beta is on (Q141) | SpireBeta.CAMP_TARGET = 1200, read by stair_camp.lua |
| PASS | The build removes Canary's banking-anywhere and leftover commands and its store window | !deposit, !withdraw, !transfer (bankers only, Q76; !balance stays), !refill, !reward, !flask, !hiddenshop and Canary's store module are taken out by tools/build_server.py (checked in the built copy and by real characters below) |
| PASS | The boot test with the in-game tests (SPIRE_TESTS=1) on a copy of exactly this commit | 602 in-game tests passed, 0 errors |
| PASS | The copy ran on its own ports and database | 7871/7872, spirebound_beta |
| PASS | In the built copy: !deposit, !withdraw, !transfer, the four leftovers and the store module are gone, !balance stays | deposit 0, withdraw 0, transfer 0, balance 1, leftovers 0, store 0 |
| PASS | check_names.py on the commit | check_names: scanned 1388 files, 0 banned hits, 0 near misses |
| PASS | check_records.py on the commit | warning QUESTIONS.md names `house_cat_walk_S_4x.gif`, which does not exist. warning PROGRESS.md is 31 KB (over 30 KB): move entries older than a few days to PROGRESS_ARCHIVE.md (rule 4). Records: 0 er |
| PASS | Started as the beta should start (no SPIRE_DEV, no test switches), the test commands do not load | server online: yes; not loaded: the /adv test commands, the /depth test commands, the /pilot test commands, the /story test commands, the test characters' starter kits; test log lines: 0 |
| PASS | The same start with the beta switch (SPIRE_BETA=1) runs as the beta | the log says the friends' beta is on |
| PASS | A start with the beta switch and SPIRE_DEV=1 is not a beta (the game refuses it) | the game logged 'beta refused' and kept the switch off |
| PASS | The live start's beta mode (tools/run_server_wsl.sh, its own lines run on a scratch folder) | beta: dev=0 beta=1; beta+dev1: REFUSED: a beta start must not have SPIRE_DEV=1 (the test commands would load); none: dev=1 beta=0; none+beta1+dev1: REFUSED: the beta switch is on with SPIRE_DEV=1 |
| PASS | BT1 house a | the owner puts a guest on the list: the owner picks up a rope in the room the same way (1 -> 2) |
| PASS | BT1 house b | a guest takes the owner's things: a guest on the owner's list, standing in the owner's room, could not pick up the owner's rope (carried 1 -> 1; the owner can, the control case above) |
| PASS | BT1 bank a | odd amounts in the bank commands: odd amounts make or lose no gold: start: bank 1000 gold 200, !deposit -100: bank 1000 gold 200, !withdraw -100: bank 1000 gold 200, !deposit 0.5 and !withdraw 0.5: bank 1000 gold 200, !withdraw 1e30 and !deposit 1e30: bank 1000 gold 200, !transfer to the partner -50, 0.5 and 1e30: bank 1000 gold 200, !deposit 100 in an open field: bank 1000 gold 200; !deposit far from any banker: refused, the gold stays in the bag (bankers only, Q76); !balance answers: yes |
| PASS | BT1 store | Canary's store window does not open: the store-open packet got no store back (no 'Mounts' page) |
| PASS | BT1 account b | one account, a second character at the same time: INFO: a second character of the same account played at the same time |
| PASS | The sign-up page | three accounts an hour from one address, the fourth refused: made, made, made, refused |
| PASS | The sign-up page and the test e-mail addresses | accepted autopilot@localhost.com (autopilot@localhost.com would be harmless: the test commands want exactly @localhost) |
| PASS | A new account is an ordinary one with no store coins | type and coins [['1', '0']] |
| PASS | BT1 lock | a locked test account cannot log in: the locked account's character never got in |
| PASS | Locking the test accounts and unlocking them again | 12 locked, 0 left after unlocking, gamemaster accounts locked: 0 |
| PASS | The season wipe takes the town project and the Floor 2 house sale announcement (BT5's drill) | on the copy's database: spirebound-works and spirebound-paid-sale gone, the Arbiter's record kept |
| INFO | Sign-up limits | 20 sign-up tries and 3 new accounts an hour from one address; nothing per day. Over Tailscale only invited machines can reach it (tried for real below) |
| INFO | Two characters of one account | maxPlayersOnlinePerAccount = 2, maxPlayersOutsidePZPerAccount = 2: one friend may play two characters at once (tried for real below); one PC can hold any number of accounts |

## The beta start, step by step (the lead's restart)

1. Choose the beta commit and run `python tools/beta_check.py --commit <sha> --write` (about 15 minutes). Everything but the
   start steps below must be PASS; the gamemaster passwords are Jay's to change (the check stays FAIL until he has).
2. `python tools/beta_check.py --start-mode beta`: every start from now on (Restart-Server, Start-Spirebound, the night
   watch's restart after a crash) runs with the test commands off (SPIRE_DEV=0) and the beta switch on (SPIRE_BETA=1);
   a start with SPIRE_DEV=1 is refused, and the game itself turns the beta off if the test commands are loaded.
3. `python tools/beta_check.py --lock-test-accounts`: the 11 test accounts can no longer log in (a ban with its own reason,
   so nothing else is touched). Gamemaster accounts and players' accounts are never locked.
4. Set the wipe date and play hours Jay gives (`SpireBeta.WIPE_DATE`, `SpireBeta.PLAY_HOURS` in lib/spirebound/beta.lua),
   commit, and run step 1 on that commit if anything else changed.
5. `windows\Restart-Server.ps1` (asks the traffic board first; backs up the world first).
6. `python tools/beta_check.py --no-copy`: "The running live server is the beta" must be PASS (the welcome line's switch
   is on, every test-only script says it did not load). Nobody changes the live copy until the weekend ends.

After the weekend: `--start-mode dev`, `--unlock-test-accounts`, then the wipe (docs/playtests/beta/weekend-sheet.md).

The live database's accounts (2 FAIL, 1 PASS, 1 INFO) are in `.local/beta/beta-check-live.md` on Jay's PC only: account names and password findings never go in the repo.

Totals: 3 FAIL, 2 DECIDE, 2 WAIT, 31 PASS, 3 INFO
