# Privacy

Claude's draft (roadmap PL11), waiting for Jay's yes. The website builds its privacy page from this file
(`tools/gen_site.py`): edit it here.

## The short version

- We keep only what the game needs: your account, your e-mail address and your characters.
- Your password is never stored, only a scrambled form of it that cannot be turned back into the password.
- Nothing is sold, there are no adverts, and the website sets no cookies.
- Ask and we delete your account: say `!report other, please delete my account` in the game.

## What is stored

- **Your account:** its name, your e-mail address, whether you have checked that address, the scrambled password, and
  the two-step login key if you switch two-step login on.
- **Your characters:** names, looks, levels, skills, items, gold, houses, quests, deaths and everything else the game
  needs to remember about them.
- **The internet address you last logged in from,** and for a few minutes the addresses that typed a wrong password
  (to slow down anyone guessing passwords).
- **Reports and staff actions:** what you send with `!report`, a gamemaster's answer, and every mute and ban with its
  reason (the gamemaster log).
- **Talking to the game's helpers:** a question typed into "Ask the Arbiter" on the wiki, and what you say to Vesper in
  the game, are sent to an AI service (Anthropic) so it can write the answer, together with the game's own wiki pages.
  Answers to the same wiki question are kept to save asking again. Do not type personal details there.
- **Mail:** when the game sends you a mail (the address check, a lost-password link), the mail goes through a mail
  service. Until one is switched on, mails stay on the game's own computer.

## What others can see

Your character's name, level, vocation, deaths and achievements appear on the website (Hall of Fame, characters, who
is online, the Memorial). Bans for cheating or real-money trading are listed in the Exile Ledger with the reason. Your
account name, e-mail address and internet address are never shown.

## Where it is kept, and for how long

- Everything is kept on the computer that runs the game, and in its backups: 24 hourly backups, 30 nightly ones and 14
  from each start of the server, the oldest replaced by the newest. Backups can also be copied to a second disk.
- Your account and characters stay until you ask us to delete them, or until a season wipe deletes the world. During
  the friends' beta everything is wiped on the date the game tells you when you log in.
- After a deletion or a wipe, the old data is gone from the backups within 30 days, as they are replaced.

## Deleting your data

Say `!report other, please delete my account` in the game, or ask a gamemaster. Your account and characters are
deleted within 30 days and fall out of the backups 30 days after that. A ban stays on the record (the account name and
the reason) so a banned player cannot simply start again.

## Changes

If this page changes, the change is announced on the website before it starts.
