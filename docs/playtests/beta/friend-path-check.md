# The friend's path, checked end to end on Jay's PC (2026-12-22)

Everything a friend does, short of a second machine (roadmap 9.1, which only Jay can do).

## What was checked, and how

| Step | Result |
|---|---|
| Package built from today's client (`tools/make_friend_client.py`, after copying the repo's client windows and installing our art, as the start script does) | 380 MB zip, 9,328 files (434 MB unpacked) |
| The installer (`setup.ps1`, the one line friends paste) on a clean folder with no repo beside it | 49 s; client unpacked, the zip removed afterwards, `otclient.exe` there |
| The client points at the address it was built for | `init.lua`: the address given to the builder (a stand-in, 100.100.100.100, for this check), port 8080 |
| Sign-up on the website | account and first character made (on a test copy of the server, port 8471) |
| Log in from the installed client | the character logged in, stood in the Arrival Yard beside Guide Pell, and logged out (server log: "has logged in", "has logged out") |
| Today's client windows and spell list | all 130 files of `client/modules` in the zip match the repo byte for byte |
| Our art and mounts | 170 Spirebound sprite and look files (6 MB): every creature, NPC and outfit look, the Fell Pony, Chime Hart and Hornwater Steer |
| Nothing secret | no passwords, keys, tokens, webhook addresses or database files; Jay's own client log and the test autopilot's files are now left out by the builder |

To make the installed client reach the test copy, the check changed one line in the unpacked copy only: the address and port (127.0.0.1, 8471 instead of 8080, which belongs to the live website). Everything else was exactly what a friend gets.

## What is in the zip

| Part | Size | Whose |
|---|---|---|
| Tibia's sprites, item looks, map and minimap (`data/things/1511`) | 112 MB, 5,827 files | CipSoft's. They are in the package on purpose: the client cannot draw anything without them. Jay's testers only; never on GitHub. |
| Spirebound's animated login screen (`modules/client_background`) | 229 MB | ours |
| The client program (`otclient.exe`) | 41 MB | OTClient (open source) |
| Images, fonts, sounds, other client windows | about 45 MB | OTClient's, plus our own windows |
| Spirebound's art (sprites and looks) | 6 MB | ours |

The login screen loop is the biggest part. If 380 MB is too slow for a friend, it could be shrunk later (fewer frames).

## What Jay does for the real 9.1 test (five steps)

1. **Turn on Tailscale on this PC** (its icon by the clock) and start the server as usual.
2. **Double-click `windows\Share-Client.bat`** and leave its window open. It rebuilds the package with this PC's Tailscale address and shares it.
3. **Send a friend the invite** in `.local\friend_invite.txt`, with your Tailscale share link added. (Or use a second computer or laptop of your own, signed in to the same Tailscale.)
4. **The friend makes an account** on the website (the invite's sign-up link), pastes the one install line into PowerShell, and logs in with the desktop shortcut.
5. **Tell Claude it worked or what went wrong** (a screenshot of any error is enough), then close the Share-Client window.
