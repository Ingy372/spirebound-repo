-- Ending a season (roadmap 8.3): what is wiped. Run OFFLINE only (tools/season_wipe.sh, windows\Season-Reset.bat),
-- after /season end has archived every character and the server has shut down. Never touches accounts, account-level
-- rewards or the Hall of Seasons. lib/spirebound/season.lua reads this same file for its safety test.
-- CR5 exploit review: the account vault is gold, so it goes with the season too (otherwise a player banks everything
-- in the vault before the wipe and starts the next season rich; DESIGN.md 7.3: nothing is a vault across seasons).
-- Exploit review part 2 (2026-12-07): the Stair Camp starts again each season (left in place, it would never pay out
-- again and last season's helpers would get next season's titles), and rewards waiting for offline fighters by name go
-- too (otherwise a new character who takes the same name next season collects them).
DELETE FROM `players` WHERE `group_id` < 4;
UPDATE `houses` SET `owner` = 0, `new_owner` = -1, `paid` = 0, `warnings` = 0, `bidder` = 0, `bidder_name` = '', `highest_bid` = 0, `internal_bid` = 0, `bid_end_date` = 0, `state` = 0, `transfer_status` = 0;
-- house contents: the engine saves each house's tiles here and loads them over the map; empty = the map's own items
DELETE FROM `tile_store`;
DELETE FROM `house_lists`;
DELETE FROM `guild_wars`;
DELETE FROM `guilds`;
DELETE FROM `market_offers`;
DELETE FROM `market_history`;
-- the account vault's own table (CR5 O3 case 4); the game makes it again on first use
DROP TABLE IF EXISTS `spirebound_vault`;
-- (BT5's restore drill, the lead 2026-12-22: the town project's progress, spirebound-works, and the Floor 2 house sale
-- announcement, spirebound-paid-sale, sent once ever, go too, so the new season starts both afresh)
DELETE FROM `kv_store` WHERE `key_name` LIKE 'player.%' OR `key_name` LIKE 'spirebound-floors%' OR `key_name` LIKE 'spirebound-secrets-public%' OR `key_name` LIKE 'spirebound-bounties%' OR `key_name` LIKE 'spirebound-headstart%' OR `key_name` LIKE 'spirebound-twinfang%' OR `key_name` LIKE 'spirebound-fortune%' OR `key_name` LIKE 'spirebound-recruit%' OR `key_name` LIKE 'spirebound-memorial%' OR `key_name` LIKE 'spirebound-openhouse%' OR `key_name` LIKE 'spirebound-houselist%' OR `key_name` LIKE 'spirebound-siege%' OR `key_name` LIKE 'spirebound-fixtureitems%' OR `key_name` LIKE 'spirebound-vault%' OR `key_name` LIKE 'spirebound-stair-camp%' OR `key_name` LIKE 'spirebound-boss-pending%' OR `key_name` LIKE 'spirebound-gear-pending%' OR `key_name` LIKE 'spirebound-works%' OR `key_name` LIKE 'spirebound-paid-sale%';
