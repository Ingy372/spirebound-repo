# Your beta weekend, on one page (DRAFT 2 for the lead, 2026-12-22)

*Roadmap BT7. Written to match the beta as built: the start steps in `docs/playtests/beta/beta-start.md` (BT1), the welcome line (BT3), the bug reports (BT4), the restore drill and the wipe (BT5) and the up-or-down line (BT6). The lead fills in the [brackets] with Jay, then links this page from `WEEKLY_REPORT.md`.*

The beta runs on your PC. When the PC is on and the server is running, friends can play. When it is off, nobody can. That is fine for a beta, and the download page tells friends whether the server is up.

## Before the weekend

**You do three things:**
1. **Pick the dates and the play hours** and tell Claude, for example "Friday 6 pm to Sunday 11 pm, wipe on Monday 5 January". Every friend reads the wipe date when they log in. The hours show on the website and the download page.
2. **Give yourself a new password.** Open `http://localhost:8080/security` in your browser and choose *new password*. The beta cannot start while your account still has the old test password.
3. **Check Tailscale:** open it from the Start menu and make sure it says *Connected*.

**Claude does the rest** (about 20 minutes, while nobody is playing):
- picks the beta build;
- checks it;
- locks the test accounts;
- restarts the server so that it runs exactly that build.

When Claude says it is done, **log in with your own character**. You should read: *"Welcome to the Spirebound beta! Everything here is wiped on [date] ..."*. If you see it, the beta is live.

**Then open the doors:**
4. **Run `windows\Open-Friend-Access.bat`** and click *Yes*.
5. **Copy your share link** at login.tailscale.com: *Machines*, the three dots next to this PC, *Share...*, *Copy share link*.
6. **Send the invite.** Claude has put it in `.local\friend_invite.txt`. Paste the share link where it says `PASTE-THE-SHARE-LINK-HERE`, then send the whole message to each friend.
7. **Run `windows\Share-Client.bat`** and leave its window open while friends install. Close it once everyone is in.

## Each evening

- **Start:** double-click **Start Spirebound**. It makes a backup first, then starts the beta build. Leave its window open. Windows will not go to sleep while the server is running.
- **Play.** A friend who finds a bug types `!report bug, <what happened>` in the game. You don't need to write anything down.
- **Stop:** double-click **Stop Spirebound** when the evening is over. The world is saved as it stops.
- **Next morning:** tell Claude "read the beta reports". Claude copies every report into the records and turns the bugs into fixes. Fixes go live only after the weekend: during the beta nobody changes the live server.

## If something breaks

| What you see | What to do |
|---|---|
| A friend can't connect | Check that Tailscale says *Connected* and the server is running, then run `windows\Open-Friend-Access.bat` again. Still stuck: tell Claude. |
| The server stopped by itself | Usually it restarts on its own within a minute. If not, double-click **Start Spirebound**. It still starts the beta build. |
| Something in the game is clearly wrong (lost items, a stuck quest) | Don't fix it yourself. Tell Claude what happened and to whom. |
| Everything is broken and you want yesterday back | Ask Claude first if you can. Otherwise stop the server, double-click `windows\Restore-Spirebound.bat` (it puts back the newest backup, the one made at the last start), then start again. Friends lose everything since that start. |
| Someone is being a pain in chat | Your GM character types `/mute <name>, 60` (an hour). The rules are under `!rules`. |

## When the weekend ends

Do these in this order. The order matters: the season has to be closed in the game **before** the wipe, or the season's records ("first to do it", for example) survive into launch.

1. **Thank your friends** and ask each one the three questions below. Ask everyone to log out.
2. **In the game, with only you online, type `/season end 1`.** It saves every character to the Hall of Seasons and shuts the server down by itself.
3. **Double-click `windows\Season-Reset.bat`** and type `WIPE` when it asks. It makes a backup, then wipes the characters, houses, guilds, the market, the town project and the Floor 2 house sale notice. Accounts are kept, so friends can come back at launch with the same login. The new season then starts.
4. **Tell Claude "the beta is over".** Claude puts the server back into its normal mode for building and unlocks the test accounts.
5. **Run `windows\Close-Friend-Access.bat`** so nobody reaches your PC's game ports until next time.

**Three questions for each friend:** What was the most fun? Where did you get stuck or bored? Would you come back at launch?

*This weekend: starts [day, time], ends [day, time], wipe on [date]. Play hours: [hours].*
