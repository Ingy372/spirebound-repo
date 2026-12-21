-- The account vault (Jay, 2026-11-12: "a banker npc that can store gold between all accounts"): gold any character on
-- the same account can reach, at any banker. A character's own bank balance still works as in Tibia (deposit, withdraw,
-- transfer); the vault sits on top of it: "vault", "vault deposit 500", "vault withdraw 500".
SpireVault = {}

local function store()
	return kv.scoped("spirebound-vault")
end

-- CR5 O3 case 4 (2026-12-21): the key-value store reaches the database only at the next server save, while a
-- character is saved at every logout: a withdrawal, a logout and a crash before the save paid the gold twice. The vault
-- is now written to its own table the moment it changes, and the banker saves the character straight after
-- (SpireVault.talk), so the database always holds both sides of a move. The table is made on first use; a vault still
-- kept in the key-value store (before this change) is read from there once.
SpireVault.TABLE = "spirebound_vault"
local tableReady = false
local function ensureTable()
	if not tableReady then
		db.query("CREATE TABLE IF NOT EXISTS `spirebound_vault` (`account_id` INT UNSIGNED NOT NULL PRIMARY KEY, "
			.. "`gold` BIGINT UNSIGNED NOT NULL DEFAULT 0) ENGINE=InnoDB")
		tableReady = true
	end
end

function SpireVault.balance(accountId)
	ensureTable()
	local q = db.storeQuery("SELECT `gold` FROM `spirebound_vault` WHERE `account_id` = " .. math.floor(tonumber(accountId) or 0))
	if q then
		local gold = Result.getNumber(q, "gold")
		Result.free(q)
		return gold
	end
	return tonumber(store():get(tostring(accountId)) or 0) or 0
end

function SpireVault.set(accountId, amount)
	ensureTable()
	local n = math.max(0, math.floor(amount))
	db.query(string.format("INSERT INTO `spirebound_vault` (`account_id`, `gold`) VALUES (%d, %d) ON DUPLICATE KEY UPDATE `gold` = %d",
		math.floor(tonumber(accountId) or 0), n, n))
	store():set(tostring(accountId), n) -- kept in step for anything still reading the old place
end

-- Pure: parse "vault deposit 500" / "vault withdraw all" -> action, amount ("all" -> -1); nil if not a vault command
function SpireVault.parse(msg)
	local lower = msg:lower()
	if not lower:find("vault", 1, true) then
		return nil
	end
	local action = lower:find("deposit", 1, true) and "deposit" or lower:find("withdraw", 1, true) and "withdraw" or "show"
	local n = tonumber(lower:match("(%d+)"))
	if lower:find("all", 1, true) then
		n = -1
	end
	return action, n
end

-- Pure: move gold between a bank balance and the vault. Returns newBank, newVault, message
function SpireVault.move(action, amount, bank, vault)
	if action == "show" then
		return bank, vault, string.format("Your account vault holds %d gold. Every character on your account can use it. Say 'vault deposit <amount>' or 'vault withdraw <amount>'.", vault)
	end
	if not amount then
		return bank, vault, "How much? Say for example 'vault deposit 1000'."
	end
	if action == "deposit" then
		local n = amount < 0 and bank or amount
		if n <= 0 or n > bank then
			return bank, vault, "Your bank balance doesn't hold that much."
		end
		return bank - n, vault + n, string.format("%d gold moved into your account vault. It now holds %d.", n, vault + n)
	end
	local n = amount < 0 and vault or amount
	if n <= 0 or n > vault then
		return bank, vault, "Your account vault doesn't hold that much."
	end
	return bank + n, vault - n, string.format("%d gold moved from your account vault to your bank balance.", n)
end

-- NPC hook for bankers: true when handled
function SpireVault.talk(npc, npcHandler, player, msg)
	local action, amount = SpireVault.parse(msg)
	if not action then
		return false
	end
	local acc = player:getAccountId()
	local before = SpireVault.balance(acc)
	local bank, vault, text = SpireVault.move(action, amount, player:getBankBalance(), before)
	player:setBankBalance(bank)
	if vault ~= before then
		SpireVault.set(acc, vault)
		player:save() -- CR5 O3 case 4: the bank balance reaches the database with the vault
	end
	npcHandler:say(text, npc, player)
	return true
end
