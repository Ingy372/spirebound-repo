# The beta invite and download page text (DRAFT for the lead, 2026-12-22)

*Draft by the BT4 session for roadmap BT2. Not yet in `tools/make_friend_client.py`: the session that rebuilds the friend package (it needs the client claim) puts the invite below into `INVITE`, and the box below that onto the download page (`INDEX`). Both must stay plain ASCII (the tool's self-test checks this) and keep `__IP__`, `8080/signup` and the `irm` line exactly as they are. The lead fills in the [brackets] with Jay.*

## The invite (replaces `INVITE`)

```text
Hey! Want to help test Spirebound, my Open Tibia server, before it opens? This is a private beta for a few friends
over [the weekend of DATE].

What to know first:
- It runs on my own PC, so you can play while my PC is on: roughly [PLAY HOURS]. If you can't connect, I'm probably
  offline; try again later.
- It's a beta: there will be bugs, and everything you do (characters, items, houses) is wiped on [WIPE DATE].
  Your account stays, so you can come back when it opens for real.
- Found a bug? In the game, type:  !report bug, <what happened>   (for example: !report bug, the cellar door won't open)
  I read every one. To report a player, use their name instead of "bug".
- The rules: type !rules in the game. Short version: be decent, no bots, no selling stuff for real money, report bugs
  instead of using them.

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

## A box for the top of the download page (`INDEX`)

```text
Spirebound private beta, [DATES]. The server runs on Jay's PC: when it is off, nobody can play (roughly [PLAY HOURS]).
Everything is wiped on [WIPE DATE]; accounts are kept. Bugs: type  !report bug, <what happened>  in the game.
Rules: !rules.
```

## Notes for whoever puts it in

- `!report` needs a name, a comma, then what happened (`SpireMod.parseReport`). A bare `!report the door is stuck` is refused, so the invite gives the `bug,` form, and BT3's welcome line should give the same form.
- If BT6 adds an "is the server up" line to the download page, the box above can say "Server: up/down" instead of the play hours.
- The self-test asserts `irm http://__IP__:8090/setup.ps1 | iex` and `8080/signup` are in both texts; this draft keeps both.
