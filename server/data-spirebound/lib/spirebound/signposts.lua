-- Signposts (Floor 1 review gap 7, docs/reviews/floor1-content-inventory-2026-12-07.md): systems nothing pointed to
-- get one line, in the world's voice, the first time a player needs them: cooking, the Season Path, treasure maps,
-- familiarity, the Arbiter's ledger and petitions, titles, auras and the task shop. Each line is said once per
-- character (kv "spirebound-signposts"). NPCs (Guide Pell, Innkeeper Roan, the taskmasters) and the Journal's
-- "How do I..." carry the same pointers for anyone who asks. The game side: scripts/spirebound/signposts.lua.
SpireSignposts = SpireSignposts or {}
local P = SpireSignposts

P.KV = "spirebound-signposts"
P.ARBITER_LEVEL = 12 -- the Arbiter opens a page on a climber who reaches this level

-- What the world says, once. arbiter = true: said in the Arbiter's voice (a status line, no name).
P.LINES = {
	cooking = "That meat would make a better meal cooked. Any fire will do it: the Hearth, a camp fire, the oven in a house. Use the fire with the food in your backpack and try ingredients together; say !cooking for your Cookbook.",
	cooked = "Your first dish, and its recipe is in your Cookbook now. Eat it before a hunt: one meal at a time, its boost lasts 30 minutes of play. Better cooks make better dishes; say !cooking to see how far you have come.",
	path = "The tower has begun to mark your season. Hunts, catches and tasks all move you along the Season Path, and its rewards are free. Say !path to see what waits along it.",
	treasure = "A tattered map with an X on it. Use it to read the clue, then use it again inside that ground: it tells you how close you are. A shovel from Merchant Wenna digs up what is buried.",
	familiarity = "Your weapon is learning your hand. Every kill you make with it adds familiarity, up to 10, and a weapon that knows you serves you better. Say !upgrade to see how far it has come.",
	ledger = "The Arbiter has opened a page for you in its ledger. Say !ledger to read what it has written. Find the tower broken, or a wish it ought to hear? Say !petition and one sentence.",
	title = "You carry a title now. Say !title to wear it above your name, or to choose among the titles you have earned.",
	aura = "An aura is yours. Say !aura to light it around you, or to put it out.",
	taskshop = "Task points! Taskmaster Rhen keeps a shop for them: say !taskshop to see what they buy.",
}
P.ARBITER = { ledger = true }

local function store(player)
	return player:kv():scoped(P.KV)
end

function P.seen(player, key)
	return store(player):get(key) ~= nil
end

-- Says the line for key once; returns the line when it was said now, else nil
function P.once(player, key)
	local line = P.LINES[key]
	if not line or P.seen(player, key) then
		return nil
	end
	store(player):set(key, os.time())
	if P.ARBITER[key] then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
	else
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
	end
	return line
end

local function hasTitle(player)
	local s = player:kv():scoped("spirebound-titles")
	local ok, keys = pcall(function() return s:keys() end)
	return ok and type(keys) == "table" and #keys > 0
end

-- Conditions checked every few seconds for online players who have not had the line yet.
-- Each is cheap and reads the player's own state only.
P.CHECKS = {
	{ key = "cooking", when = function(p) return p:getLevel() >= 5 and (p:getItemCount(3577) > 0 or p:getItemCount(3582) > 0 or SpireFishing.count(p, 3578) > 0) end },
	{ key = "treasure", when = function(p) return SpireAdventureData and p:getItemCount(SpireAdventureData.mapItem) > 0 end },
	{ key = "path", when = function(p) return SpirePath and (SpirePath.state(p).points or 0) > 0 end },
	{ key = "taskshop", when = function(p) return SpireTasks and (SpireTasks.scope(p):get("points") or 0) > 0 end },
	{ key = "title", when = hasTitle },
	{ key = "aura", when = function(p) return SpireAuras and #(SpireAuras.owned(p) or {}) > 0 end },
	{ key = "ledger", when = function(p) return p:getLevel() >= P.ARBITER_LEVEL end },
}

-- One pass for one player: says every line whose moment has come (returns the keys said)
function P.check(player)
	local said = {}
	for _, c in ipairs(P.CHECKS) do
		if not P.seen(player, c.key) then
			local ok, yes = pcall(c.when, player)
			if ok and yes and P.once(player, c.key) then
				table.insert(said, c.key)
			end
		end
	end
	return said
end

-- tests
function P.forget(player)
	for key in pairs(P.LINES) do
		store(player):remove(key)
	end
end
