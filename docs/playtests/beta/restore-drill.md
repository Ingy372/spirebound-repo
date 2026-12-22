# Restore drill and wipe rehearsal (BT5, 2026-12-22)

The first time we have proved, on this PC, that a backup really brings the game back, and that the season wipe takes away what it should and keeps the accounts. Everything ran on **scratch copies** of the database and on a **test copy of the server on its own ports (7981/7982)**. Jay's live database, the live server and the files in `backups/` were only read, never changed.

Run it again any time (inside WSL, from a built test copy): `python3 tools/restore_drill.py`. It passed three times in a row.

## What was restored

- Backup used: the newest one, `spirebound_2026-12-21_22-05-16.sql.zip` (71 KB), taken last night when the server started.
- Inside it: 76 tables, 50 characters (48 players and 2 staff), 14 accounts, 279 saved house tiles. **Nobody owned a house in it**, so the drill gave a test character a house to check houses properly (step 2).
- The real character checked: **Spell Guy** (level 15), the one with the most in its depot: 360 gold in the bank, 20 items carried, 9 in the depot.

## The steps and how long each took

| Step | What happened | Time | Result |
|---|---|---|---|
| 1. Restore the backup into a scratch database | unzip and load, the same way `Restore-Spirebound` does | 1.9 s | all 76 tables back |
| 2. Start a test server on the restored copy and play | Spell Guy logged in and out over the real game connection. A test character took gold house 30, dropped a rope inside it and put 12,345 gold in the bank. The server was shut down, so it saved everything | 30 s (the server starts in about a second and shuts down in 3) | everything saved, nothing lost |
| 3. Back up that copy and restore it into a second scratch database | the same commands as `Backup-Spirebound` and `Restore-Spirebound` | 3.0 s (backup 0.2 s, restore 1.1 s) | every table has the same number of rows |
| 4. Start a test server on the second copy | Spell Guy and the test character logged in again | 26 s | house 30 still the test character's, the rope still on its floor, the bank still 12,345. Spell Guy's bank, backpack and depot were exactly as in the backup. No errors |
| 5. Season wipe on the second copy | `season_wipe.sql`, as `Season-Reset` runs it | 1.8 s (the wipe itself well under a second) | table-by-table list below |
| 6. Start a test server on the wiped copy | a kept account made a new character and logged in | 15 s | the new season started with no errors; the house was free and the bank empty |

The whole drill takes about 1.5 minutes. The rehearsal command the roadmap names (`tools/season_wipe.sh rehearse`) also worked on its own scratch database in 2.2 s: 48 characters went to 0, 14 accounts and 2 staff kept.

**One thing that looked like a failure and wasn't:** when Spell Guy logged in, one item was added to his backpack: the "Empty Wasp Comb" keepsake, a reward that was waiting for him and was handed over at login. Nothing was taken away.

## What the wipe removes and what it keeps

**Removed** (every player character, and everything that belongs to one):
- all 48 player characters, with their backpacks and worn items (566 item rows went to 5, which belong to the 2 staff characters), depots, deaths, kills, spells and quest progress;
- every house owner, every house's saved contents (279 saved tiles to 0) and the guest lists;
- guilds, guild wars, the market (offers and history) and the account vault;
- all saved character data (2,736 rows) and these world records: which floors are open, waiting boss and gear rewards for offline players, the head start, the Stair Camp, the house list, Twinfang, fortunes, recruits, memorials, open houses, sieges, house fixtures, bounties and the public secret board;
- friend lists (each list belongs to a character).

**Kept:**
- **every account** (15 of 15), its login sessions and two-factor setting, so friends can come straight back at launch;
- account rewards and anything bought in the shop (58 account records, 4 shop purchases);
- the 2 staff characters (Jay and GOD), with their items;
- the Hall of Seasons (empty so far);
- the houses themselves (all 280, now for sale again), the towns and the server settings.

## Kept, and worth a decision before launch

These survive the wipe today. None of them breaks anything, but a "fresh world" at launch may want some of them gone:

1. **The season number does not move on by itself.** Only `/season end` in the game moves it on, and it also archives every character to the Hall of Seasons first. If the wipe is run without it, the world stays in season 1, and season-1 records survive, such as the "first to do it" list (12 entries), so nobody could be first at those things again. **Recommended:** always say `/season end` in game, then stop the server, then run the wipe. The weekend sheet should say so.
2. **The town project** (`spirebound-works`) keeps its progress, so a project the beta friends half filled carries on at launch.
3. **The Floor 2 house sale announcement** (`spirebound-paid-sale`) is sent once, ever. After the wipe it would not be announced again when Floor 2 opens.
4. **The Arbiter's history** (its 20 or so tables: deaths, money, ground hours, house notes, standing) still names last season's characters. It is the game manager's memory, so keeping it looks right, but it will talk about people who no longer exist.
5. Small, and gone on their own soon: guild beacons and party-partner notes run out with time, and the arena's last best fighter is just a name.

**Recommendation for the lead:** keep 1 as a step on the weekend sheet; wipe 2 and 3 for the launch (two more lines in `season_wipe.sql`); keep 4. I left `season_wipe.sql` as it is, because the wipe list is Jay's call (the roadmap's recommendation is "wipe characters, houses, guilds and the market as a season does, keep the accounts", which is what it does today).

## What failed or is worth knowing

- **Nothing failed in the restore or the wipe.**
- **The night testers' new check breaks the boot test inside WSL and on Linux.** `tools/nightrun/handcheck.py` runs `wsl -e lua5.1 ...`, and inside WSL there is no `wsl` command, so `night.py selftest` and the whole boot test fail there. The last commit fails this way on its own. I patched only my throw-away test copy to run `lua5.1` directly, and did not change the file (another session's work). The fix: call `lua5.1` directly when the script is already running on Linux.
- **Backups are kept 14 at a time.** Every backup, restore and wipe adds one and deletes the oldest (`tools/db_wsl.sh`). Restoring a backup more than a few days old means choosing it before a few restarts push it out.
- **A backup is only as new as the last server start** (the start script makes one). The newest backup was from yesterday evening, so anything played since then would be lost if the database had to be restored today.
- **A restore does not empty the database first.** Each table in the backup replaces the same table, but a table the game has made since the backup (for example the account vault, made on first use) stays. Harmless today; the drill restores into an empty scratch database, so it does not show this.
