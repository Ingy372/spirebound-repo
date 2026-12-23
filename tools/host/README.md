# Putting Spirebound on a rented machine (PL12)

These scripts take a fresh Ubuntu machine (24.04 or later) to a running Spirebound: the game server, the login
service and website, the database, the night watch, the firewall, and a way to update and to go back. Nothing here
is used on Jay's PC; his PC keeps running the game as before. Renting the machine is Jay's decision (it costs money);
the scripts are ready for the day he does.

## The first time (about 15 minutes)

As root on the new machine, with the game's repository reachable (a GitHub address, or a folder):

```
git clone --depth 1 https://github.com/Ingy372/spirebound-repo /root/spirebound-setup
bash /root/spirebound-setup/tools/host/install.sh --from https://github.com/Ingy372/spirebound-repo --public-ip <the machine's address>
bash /root/spirebound-setup/tools/host/status.sh
```

A private repository needs a read-only deploy key on the machine first (GitHub: the repository's Settings, Deploy
keys); the key stays on the machine and never goes in git.

What it sets up:

| | |
|---|---|
| `/opt/spirebound/releases/` | one folder per version of the game, each built and ready |
| `/opt/spirebound/current` | points at the version that runs |
| `/opt/spirebound/backups/` | every database backup (one folder for all versions) |
| `/opt/spirebound/logs/` | the server, website and night watch logs |
| `/etc/spirebound/env` | this machine's settings, with the database password made at install (root and the game only) |
| `spirebound-game` | the server; started at boot, and again after a crash (at most three times an hour, then it waits for a person) |
| `spirebound-web` | the login service and the website |
| `spirebound-watch` | the night watch: takes a backup before it restarts a crashed server, writes its notes |
| firewall | SSH and the game's three ports open, everything else closed; the database answers on the machine only |

## An update

```
bash /root/spirebound-setup/tools/host/update.sh --ref main
```

It builds the new version beside the running one (players keep playing), takes a backup, stops the server (it saves),
switches, and starts it. If the new version does not come up within five minutes it goes back by itself.

## Going back

```
bash /root/spirebound-setup/tools/host/rollback.sh
```

Back to the version that ran before the last update; characters keep what they did since. `--with-database` also
puts the database back as it was just before that update (only if the update damaged it: players lose what they did
since).

## How it was tested

On a brand new WSL Ubuntu 24.04 machine on Jay's PC (`spire-host-test`, its own ports so nothing touched the live
server): install, a test character logging in through the login service, an update to a newer commit, and a rollback.
The proof is in `docs/playtests/beta/host-scripts-check.md`.
