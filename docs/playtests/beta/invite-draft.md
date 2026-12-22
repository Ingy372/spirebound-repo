# The beta invite and download page text (DRAFT 2 for the lead, 2026-12-22)

*Roadmap BT2. Not yet in `tools/make_friend_client.py`. The session that rebuilds the friend package from the beta client (it needs the `client` claim) puts the invite below into `INVITE` and the box below into the download page (`INDEX`), just above the line BT6 added that says whether the server is up. Both texts must stay plain ASCII (the tool's self-test checks this) and must keep `__IP__`, `8080/signup` and the `irm` line exactly as they are. The lead fills in the [brackets] with Jay. They are the same dates as in `SpireBeta.WIPE_DATE` and `SpireBeta.PLAY_HOURS` (`server/data-spirebound/lib/spirebound/beta.lua`), which friends also read in the game and on the website.*

## The invite (replaces `INVITE`)

```text
Hey! Want to help test Spirebound, my Open Tibia server, before it opens? This is a private beta for a few friends,
[DATES].

What to know first:
- It runs on my own PC, so you can only play while my PC is on: roughly [PLAY HOURS]. The download page below
  says whether the server is up right now.
- It's a beta: there will be bugs, and everything you do (characters, items, houses) is wiped on [WIPE DATE].
  Your account stays, so you can come back with the same login when it opens for real.
- Found a bug? In the game, type:  !report bug, <what happened>
  (for example: !report bug, the cellar door won't open). I read every one. To report a player, put their
  name in place of "bug".
- The rules: type !rules in the game. Short version: be decent, no bots, no selling things for real money, and
  report bugs instead of using them.

How to join (about 10 minutes):
1. Install Tailscale (free): https://tailscale.com/download - and sign in (Google, Microsoft or GitHub is fine).
2. Open this link to get access to my server (it only shows you my game, nothing else of mine):
   PASTE-THE-SHARE-LINK-HERE
3. Make your account: http://__IP__:8080/signup
4. Install the game: open PowerShell (Windows key, type PowerShell) and paste this line:
   irm http://__IP__:8090/setup.ps1 | iex
   It puts a Spirebound shortcut on your desktop. (Everything with pictures: http://__IP__:8090/)
5. Log in, follow the stone path, and tell me what you think!

At the end I'll ask you three things: what was the most fun, where you got stuck or bored, and whether you'd come
back at launch.
```

## The box for the download page (`INDEX`, above the up-or-down line)

```text
Spirebound private beta, [DATES]. Everything is wiped on [WIPE DATE]; your account is kept.
Found a bug? Type  !report bug, <what happened>  in the game. The rules: !rules.
```

The play hours are not in the box, because BT6's line under it already shows them (*"The server is up. Play hours: ..."*), read from `SpireBeta.PLAY_HOURS`.

## Checked against what is built (2026-12-22)

- **The report form** is the same one the welcome line gives (BT3: *"!report bug, <what happened>"*), and the only form `!report` accepts: a name, a comma, then at least 5 characters.
- **The wipe** keeps accounts and removes characters, items, houses, guilds and the market (BT5, `windows\Season-Reset.bat`), so "your account is kept" is true.
- **`!rules`** answers in the game, and the same rules are at `/rules` on the website.
- **The self-test** asserts that the `irm http://__IP__:8090/setup.ps1 | iex` line and `8080/signup` are in both texts. This draft keeps both.
- **The package itself** is still the one from 2026-12-11. It must be rebuilt from the beta commit's client before the invite is sent (beta-start step 3).
