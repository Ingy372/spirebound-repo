# Host scripts check (PL12, 2026-12-22)

`tools/host/` was tried on a brand new WSL machine on Jay's PC (Ubuntu 24.04, made for the test as
`spire-host-test`, on its own ports 8171/8172/8181 and database port 3317 so nothing touched the live server, the
night server or any test copy). The whole run was scripted and done three times; the last run, on a freshly made
machine, passed every step:

| Step | What happened | Login proof |
|---|---|---|
| 0 | a fresh Ubuntu 24.04, nothing in /opt | |
| 1 | `install.sh` on an older commit (4780de7d): packages, database with a password made on the machine, build, three services | sign-up on the website, login service, the character enters the game: PASS |
| 2 | the server is killed (`kill -9`) | systemd started it again by itself (1 restart): PASS |
| 3 | `update.sh --ref main`: built beside the running server, backup, switch | the same account and character: PASS |
| 4 | `rollback.sh` | back on 4780de7d, the account still there: PASS |
| 5 | an update that does not come up in time (`--wait 1`) | it went back to 4780de7d by itself and exited 1: PASS |
| 6 | `rollback.sh --with-database` | an account made after the update's backup is gone, the rest kept: PASS |

The login proof is `tools/host/prove_login.py`: the website's sign-up form, the login service (what the client's login
screen sends) and the game protocol the client speaks (`tools/loadbot.py`). The real OTClient was proven against a
test server in `friend-path-check.md`; it was not opened here because a night run was on.

At the end: four services enabled and running (mariadb, spirebound-game, spirebound-web, spirebound-watch), the database
listening on the machine only (127.0.0.1:3317), `/etc/spirebound/env` readable by root and the game only (640).

Found and fixed on the way:
- the database's root is refused over the network, and the game's own MYSQL_HOST setting sent it there: root commands
  now always use the local socket (install, update, rollback and `tools/db_wsl.sh`, 1eaf8f39);
- systemd's crash limit (3 starts an hour) also counted planned restarts from updates: they reset it first;
- a short commit id cannot be fetched shallowly: the scripts say to give the full one;
- every WSL machine shares one network, so the test needed ports no other copy uses, and the firewall could not be
  switched on in it (it would have closed ports for the live server);
- `ufw allow OpenSSH` fails on a machine without that profile, which would have stopped the install there: SSH is
  opened by its number (22) now.

The firewall (`tools/host/firewall.sh`), proven on its own: run inside a separate network space in the test machine
(its own network card, so the shared network and the live server were untouched), with something answering on
22, 8171, 8172, 8181, 3317 (the database's port) and 9999. Before it every port answered; after it 22, 8171, 8172 and
8181 still answered and 3317 and 9999 were closed. Afterwards the shared network had no firewall rules and the test
machine's firewall was switched off.

Not done yet (the second half of PL12): running the same scripts on the machine Jay rents (10.1).
