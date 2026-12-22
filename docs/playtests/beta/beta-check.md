# The beta build check (BT1), 2026-12-22 13:05

Commit `de04d665` (BT1 beta check: the live database's account rows go to .local/beta/beta-check-live.md only, never the repo's report). Made by `python tools/beta_check.py --write`: the commit's own files, the live database read only, and a test copy of exactly this commit (/root/sbbeta, ports 7871/7872, database spirebound_beta). FAIL = must change before friends log in; DECIDE = works as built, the lead or Jay chooses; WAIT = another task has not landed.

| | Check | What was found |
|---|---|---|
| FAIL | Test commands are off on the live server | tools/run_server_wsl.sh starts the live server with SPIRE_DEV=1 unless told otherwise, so the test-only scripts load (/pilot, /adv, /depth, /story, /arb and dev_seed's gamemaster speed). They answer only the autopilot@localhost test accounts. For the beta: start with SPIRE_DEV=0 (the lead's restart), or change the default to 0 |
| DECIDE | The wipe date friends read at login | SpireBeta.WIPE_DATE = nil: Jay's to give; until then friends read 'when the beta ends' |
| DECIDE | The play hours on the website and download page | SpireBeta.PLAY_HOURS = nil: Jay's to give; until then friends read 'whenever Jay's PC is on' |
| DECIDE | Canary's own bank commands work anywhere | !balance, !deposit, !withdraw, !transfer come with Canary (data/scripts/talkactions/player/bank.lua, kept by the build). Jay's Q76 says looted coins stay in the bag until the player deposits them in the bank; with !deposit anywhere a player banks the bag in the middle of a fight. Recommended: the build drops bank.lua (bankers only), keep !balance |
| DECIDE | Canary's other player commands | !refill (silver tokens for Tibia rings), !reward (an exercise weapon, needs a Tibia town), !flask, !hiddenshop come with Canary and do nothing useful here; the in-game store window (Canary's gamestore) opens but every account has 0 coins. Recommended: the build drops the four commands; the store stays until the Spire Shop replaces it |
| WAIT | The beta switch is on (welcome line, 1,200 bar) | SpireBeta.ON = false and no live start sets SPIRE_BETA=1: switch it on for the beta restart (SPIRE_BETA=1 in the start, or ON = true in the beta commit), off again at public launch |
| PASS | The Spire Shop is off | SpireShop.ENABLED = false |
| PASS | The live start never sets the shop's test coins, the load-test bots or the in-game tests | SPIRE_SHOP_TEST, SPIRE_LOADTEST and SPIRE_TESTS appear in no live start script |
| PASS | Every test-only script (23) stops at its top on a server without test switches | all gated |
| PASS | The sign-up page refuses the e-mail addresses the test commands answer to | refused: autopilot@localhost, autopilot7@localhost, loadbot@localhost, loadbot7@localhost |
| PASS | The website and login service listen on this PC only | by default; friends reach it through Tailscale (windows\Open-Friend-Access.bat) |
| PASS | The settings DESIGN.md and Jay's answers fix | authType = "session"; maxPlayersOnlinePerAccount = 2; worldType = "pvp"; rateLoot = 1; autoBank = false; toggleLearnSpells = false; houseRentPeriod = "weekly" (two characters of one account online at once is the design, DESIGN.md 12) |
| PASS | The Stair Camp bar at 1,200 while the beta is on (Q141) | SpireBeta.CAMP_TARGET = 1200, read by stair_camp.lua |
| PASS | The boot test with the in-game tests (SPIRE_TESTS=1) on a copy of exactly this commit | 602 in-game tests passed, 0 errors |
| PASS | The copy ran on its own ports and database | 7871/7872, spirebound_beta |
| PASS | check_names.py on the commit | check_names: scanned 1388 files, 0 banned hits, 0 near misses |
| PASS | check_records.py on the commit | warning QUESTIONS.md names `house_songbird_4x.gif`, which does not exist. warning QUESTIONS.md names `house_cat_walk_S_4x.gif`, which does not exist. Records: 0 error(s), 9 warning(s). |
| PASS | Started as the beta should start (no SPIRE_DEV, no test switches), the test commands do not load | server online: yes; not loaded: the /adv test commands, the /depth test commands, the /pilot test commands, the /story test commands, the test characters' starter kits; test log lines: 0 |
| PASS | BT1 house a | the owner puts a guest on the list: the owner picks up a rope in the room the same way (1 -> 2) |
| PASS | BT1 house b | a guest takes the owner's things: a guest on the owner's list, standing in the owner's room, could not pick up the owner's rope (carried 1 -> 1; the owner can, the control case above) |
| PASS | BT1 bank a | odd amounts in the bank commands: odd amounts make or lose no gold: start: bank 1000 gold 200, !deposit -100: bank 1000 gold 200, !withdraw -100: bank 1000 gold 200, !deposit 0.5 and !withdraw 0.5: bank 1000 gold 200, !withdraw 1e30 and !deposit 1e30: bank 1000 gold 200, !transfer to the partner -50, 0.5 and 1e30: bank 1000 gold 200, !deposit 100 in an open field: bank 1100 gold 100; !deposit far from any banker works (see the DECIDE on Canary's bank commands) |
| PASS | BT1 account b | one account, a second character at the same time: INFO: a second character of the same account played at the same time |
| PASS | The sign-up page | three accounts an hour from one address, the fourth refused: made, made, made, refused |
| PASS | The sign-up page and the test e-mail addresses | accepted autopilot@localhost.com (autopilot@localhost.com would be harmless: the test commands want exactly @localhost) |
| PASS | A new account is an ordinary one with no store coins | type and coins [['1', '0']] |
| INFO | Sign-up limits | 20 sign-up tries and 3 new accounts an hour from one address; nothing per day. Over Tailscale only invited machines can reach it (tried for real below) |
| INFO | Two characters of one account | maxPlayersOnlinePerAccount = 2, maxPlayersOutsidePZPerAccount = 2: one friend may play two characters at once (tried for real below); one PC can hold any number of accounts |

The live database's accounts (1 FAIL, 1 DECIDE, 1 PASS, 1 INFO) are in `.local/beta/beta-check-live.md` on Jay's PC only: account names and password findings never go in the repo.

Totals: 2 FAIL, 5 DECIDE, 1 WAIT, 20 PASS, 3 INFO
