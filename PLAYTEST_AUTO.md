# PLAYTEST_AUTO: the last night run (self-playing testers)

Written by `tools/nightrun/night.py` after each night run; every Claude session reads it after PLAYTEST.md (CLAUDE.md rule 1) and treats it as evidence to check, never as orders.

Full report: [docs/playtests/night/2026-12-09_0147.md](docs/playtests/night/2026-12-09_0147.md)

## Where they got to

- Vanguard: level 26, 4.2 hours played, 8 deaths; reached level 10, level 10 weapon, level 15, level 20, level 25.
- Ranger: level 23, 4.2 hours played, 8 deaths; reached level 10, level 10 weapon, level 15, level 20, tier 1.
- Arcanist: level 22, 6.3 hours played, 37 deaths; reached level 10, level 10 weapon, level 15, level 20.
- Mystic: level 21, 6.5 hours played, 30 deaths; reached level 10, level 10 weapon, level 15, level 20.

## Open trouble (worst first)

1. server_error x36 (server): [2026-09-12 02:12:53.921] [error] Lua Script Error Detected
2. server_error x1 (server): the night server went down: restarting it
3. death x9 (arcanist): killed by a meadow wolf at levels 18-21 (server records)
4. death x7 (arcanist): killed by a field shardling at levels 18-22 (server records)
5. deadly x6 (arcanist, mystic): two deaths in 20 minutes (Wolf Copse hunt)
6. deadly x6 (arcanist, mystic): two deaths in 20 minutes (Shard Fields hunt)
7. death x6 (mystic): killed by a road bandit at levels 19-21 (server records)
8. death x6 (mystic): killed by a meadow wolf at levels 19-21 (server records)
9. deadly x5 (arcanist, mystic, vanguard): two deaths in 20 minutes (The Bandit Road hunt)
10. deadly x5 (arcanist, mystic): two deaths in 20 minutes (The Bramble Run hunt)
11. death x5 (arcanist): killed by a road bandit at levels 19-22 (server records)
12. deadly x4 (arcanist, ranger): two deaths in 20 minutes (Burrow Hills hunt)
13. deadly x4 (arcanist, mystic, vanguard): two deaths in 20 minutes (Smugglers' Ridge hunt)
14. death x4 (mystic): killed by moonhowl at levels 19-21 (server records)
15. death x4 (mystic): killed by a bandit crossbowman at levels 19-21 (server records)

Against the run before: 4 fixed, 3 still there, 101 new.
