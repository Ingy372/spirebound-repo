-- SH8: the Spire Shop open for the night testers (tools/nightrun/shopper.py). Only when the server was started with
-- SPIRE_SHOP_TEST=1 (tools/nightrun/sbnight.sh sets it for the night server; the live server never does). The shop is
-- switched on, and the test accounts (autopilot*@localhost, server/sql/dev_accounts.sql) are given test coins when they
-- log in with fewer than SPIRE_SHOP_TEST_COINS left: never real money, never a real player's account.
if os.getenv("SPIRE_SHOP_TEST") ~= "1" then
	return
end

SpireShop.ENABLED = true
local TOP_UP = 20000
local LOW = 5000

local function isTester(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^autopilot%d*@localhost$") ~= nil
end

local login = CreatureEvent("SpireShopTestLogin")
function login.onLogin(player)
	if isTester(player) and SpireShop.coinsOf(player) < LOW then
		SpireShop.setCoins(player, TOP_UP)
		logger.info("[Spirebound] shop test: {} given {} test coins", player:getName(), TOP_UP)
	end
	return true
end
login:register()
logger.info("[Spirebound] shop test: the Spire Shop is on for the night testers (test coins only)")
