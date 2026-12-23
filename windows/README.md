# Playing Spirebound on your PC

The game server runs inside **WSL** (the free Ubuntu that Windows keeps inside itself); the game client is a normal Windows program. Nothing is uploaded anywhere.

1. **Play:** double-click the **Play Spirebound** shortcut on the desktop (it runs `Start-Spirebound.bat`). It saves a backup, starts the server (a black window; leave it open), waits until the server is ready, then opens the client. The first start builds the server and the client and takes several minutes.
2. **Log in:** account `jay@localhost`, password `spirebound`. See `MORNING.md` for the list of test characters.
3. **Stop:** double-click **Stop Spirebound** (`Stop-Spirebound.bat`).

**Backups:** `Start-Spirebound.bat` saves a copy of your world into the `backups` folder before every start and keeps the newest 14. Double-click `Backup-Spirebound.bat` for one any time. To go back, stop the server and double-click `Restore-Spirebound.bat` (it saves the current state first).

**Ending a season:** in the game, say `/season end <number>` (it archives everyone and shuts the server down), then double-click `Season-Reset.bat`. It asks you to type WIPE, makes a backup, wipes characters, houses, guilds and the market (accounts and account rewards are kept) and starts the new season.

How it fits together
- `tools/run_server_wsl.sh` (run by Start): copies the repo into WSL, builds the Linux server, makes sure the database and test accounts exist, starts the server and the local login service (`tools/login_server.py`, port 8080, which hands the character list to the client).
- `Install-Client.bat` builds only the client (Start does this by itself if the client is missing). The older `Install-Spirebound.bat` builds a fully native Windows server instead; it is not used right now.
- `tools/winui/*.ps1` are small helpers Claude uses to drive and screenshot the client for testing.

If something fails, copy the red text into `PLAYTEST.md` and Claude will fix it next session.

## Accounts (2026-11-13)
- **Make an account:** while the server is running, open http://localhost:8080/signup in a browser on this PC.
- **Test accounts:** starting the server no longer resets the test account "jay". If you ever need it back, double-click `Make-Test-Accounts.bat` (local testing only; its password is public).

## A Grok play tester (optional, costs a little per run)
Grok can play a brand-new character on your server and write a playtest report, like a first-time player would.
1. Sign in at console.x.ai (your X account works). This is xAI's developer site; your Grok subscription does **not**
   include it. Add some credits under Billing and set a spending limit there.
2. Create an API key (it starts with `xai-`).
3. Double-click `windows\Grok-Playtest.bat`. The first time, it opens `server\local.env` in Notepad: replace
   `paste-your-key-here` with your key and save. (That file never goes to GitHub.)
4. Start the server (`Start-Spirebound.bat`), then double-click `Grok-Playtest.bat` again. A game window opens and
   Grok plays for up to 40 minutes (60 moves). Don't use the game window while it plays.
5. The report lands in `docs\playtests\` (the newest `grok_` file). Tell Claude it's there.

## Friends and a Grok Bot over Tailscale (roadmap 9.1)
Players on your private Tailscale network can join your server; nobody else on the internet can, and your home
address is never shown. The same steps work for a friend (on Windows they use the normal client package) and for a
Grok Bot (its cloud computer runs Linux; the setup script installs the client with Wine).

**Once:**
1. Open Tailscale from the Start menu on this PC and make sure it says *Connected*.
2. Restart the server (Stop-Spirebound, then Start-Spirebound).
3. Double-click `windows\Open-Friend-Access.bat` and click *Yes* on the administrator prompt. It shows your
   Tailscale address (starts with 100.). It only opens the game's ports, and only on that address. It also sets
   itself up to come back after every restart of the PC (before 2026-12-22 a restart quietly closed it); run it once
   more if you ran it before that day.
4. In the Tailscale admin console (login.tailscale.com) under **Access controls**, keep the bot away from your other
   devices: add `"tag:grokbot": ["autogroup:admin"]` to `"tagOwners"`, make sure the general rule is for
   `"autogroup:member"` (not `"*"`), and add the rule
   `{"action": "accept", "src": ["tag:grokbot"], "dst": ["YOUR-100-ADDRESS:8080,7172,8090"]}`.
5. Under **Settings > Keys**, generate an auth key: *Ephemeral* on, *Reusable* off, tag `tag:grokbot`.

**Inviting a friend on Windows:**
1. In the Tailscale admin console (login.tailscale.com), open **Machines**, click the three dots next to this PC and
   choose **Share...**, then **Copy share link**. (Sharing shows your friend only this PC, and your access controls
   still decide which ports they reach.)
2. Double-click `windows\Share-Client.bat` and leave its window open while they install.
3. Open `.local\friend_invite.txt`, paste the share link where it says `PASTE-THE-SHARE-LINK-HERE`, and send the whole
   message to your friend. It walks them through Tailscale on a phone or a PC (install, accept your invite with the
   same account, switch it on, type http:// and not https://, what the page looks like when it worked, and the three
   commonest problems with their fix), making their account on the website, and one line in PowerShell that installs
   the game with a desktop shortcut. One share link per friend. The same steps with pictures are on the download
   page, `http://<your 100. address>:8090/`.
4. Running the same PowerShell line again later updates their game to your latest client.

**Each time a tester installs:**
1. Double-click `windows\Share-Client.bat` and leave its window open (it builds the client package and shares it on
   your Tailscale address). Close it when they've installed.
2. For a Grok Bot: open `.local\grok_bot_brief.txt` (Share-Client writes it), replace `PASTE-THE-TAILSCALE-KEY-HERE`
   with the key from step 5, and paste the whole text to your Grok Bot. Its account is `grokbot` (password in the
   brief); its character is "Grok Tester".
3. When the bot sends its report, save it in `docs\playtests\` or paste it to Claude.

To check on this PC (no administrator needed): double-click `windows\Check-Friend-Access.bat`; all three ports should say open, and after a restart it shows when the restart task last ran.

To check from a phone on Tailscale: open `http://YOUR-100-ADDRESS:8080/wiki` in its browser; the wiki should load.

If Open-Friend-Access shows no prompt or your friend still can't connect, Share-Client also opens a *Tailscale relay* window that does the same job without administrator rights; leave it open while friends play.

To shut it again: `windows\Close-Friend-Access.bat`.

## The website on a public https:// address (roadmap 7.1b; only when you decide to go public)

The website (sign-up, make another character, account security) normally only works on this PC and for friends on
your Tailscale network. To let anyone on the internet sign up, over a secure https:// address:

1. Make sure the server is running.
2. Double-click `windows\Open-Public-Website.bat`. The first time, Tailscale may show a link asking you to allow
   "Funnel" for your account: open it, click allow, then run the .bat again.
3. It prints your public address (it ends in `.ts.net`). That is the link players use. It is free; nothing to buy.

Only the website goes public; the game itself still needs Tailscale (or a host, later). To take the website off the
internet again: `windows\Close-Public-Website.bat`.
