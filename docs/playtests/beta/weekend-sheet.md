# Your beta weekend, on one page (DRAFT for the lead, 2026-12-22)

*Draft by the BT4 session (roadmap BT7). The lead fills in the [brackets] and checks each step against BT1 to BT6 once they are done, then links it from `WEEKLY_REPORT.md`.*

The beta runs on your PC. When your PC is on and the server window is open, friends can play. When the PC is off or asleep, nobody can, and that is fine for a beta: the invite tells them so.

## Before the weekend (once, about 15 minutes)

1. **Tell Claude "the beta starts [day]".** Claude checks the beta build, puts it live and restarts the server. You don't need to do anything for this.
2. **Open Tailscale** from the Start menu and check that it says *Connected*.
3. **Double-click `windows\Open-Friend-Access.bat`** and click *Yes*. It shows your Tailscale address, which starts with 100.
4. **Get your share link:** go to login.tailscale.com, then *Machines*, click the three dots next to this PC, then *Share...*, then *Copy share link*.
5. **Send the invite:** open `.local\friend_invite.txt`, paste the share link where it says `PASTE-THE-SHARE-LINK-HERE`, and send the whole message to each friend.
6. **Double-click `windows\Share-Client.bat`** and leave its window open while friends install. Close it once everyone is in.

## Each evening

- **Start:** double-click **Start Spirebound** (`windows\Start-Spirebound.bat`). It makes a backup first, then starts the server. Leave its window open.
- **Play** with your friends. A friend who finds a bug says `!report bug, <what happened>` in the game. You don't have to write anything down.
- **Stop:** double-click `windows\Stop-Spirebound.bat` when the evening is over. The world is saved as it stops.
- **Next day:** tell Claude "read the beta reports". Claude collects every `!report` (with `tools/beta_reports.py`) into `docs/playtests/beta/reports.md` and turns the bugs into fixes.

## If something breaks

| What you see | What to do |
|---|---|
| A friend can't connect | Check that Tailscale says *Connected* and the server window is open. Run `windows\Open-Friend-Access.bat` again. Still stuck: tell Claude. |
| The server window closed by itself | Double-click **Start Spirebound** again. The night watch usually restarts a crashed server on its own within a minute or two. |
| Something in the game is clearly wrong (lost items, a stuck quest) | Don't fix it yourself. Tell Claude what happened and who it happened to. |
| Everything is broken and you want yesterday back | Stop the server, double-click `windows\Restore-Spirebound.bat` (it puts back the newest backup), then start again. Friends lose what they did since that backup. Best to ask Claude first. |
| Someone is being a pain in chat | Your GM character can mute them: `/mute <name>, 60`. The rules are in `!rules`. |

## When the weekend ends

1. **Tell your friends** the beta is over and thank them. Ask each one the three questions below.
2. **Tell Claude "end the beta".** Claude reads the last reports, rehearses the wipe on a copy first, then wipes characters, houses, guilds and the market. Friends keep their accounts so they can come back at launch. [BT5 decides the wipe list; the lead checks this line against it.]
3. **Run `windows\Close-Friend-Access.bat`** if you don't want anyone on your PC's game ports until next time.

**Three questions for each friend:** What was the most fun? Where did you get stuck or bored? Would you come back at launch?

*Dates for this weekend: starts [day, time], ends [day, time], wipe on [date]. Play hours: [when the PC is on].*
