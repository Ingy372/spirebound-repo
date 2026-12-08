-- NF7 (NR8 proof `sell_bank`, 2026-12-07): only Trader Osric (and the manor's housekeeper) buys what monsters drop,
-- and the shops a new player visits first never said so: last night's Ranger carried 28 rat tails while too poor for
-- food. Now a shopkeeper asked to trade or sell by someone carrying creature loot (an item with a "Dropped by" line,
-- SpireMaterials.where) says once in a while where to take it. Every generated shop calls SpireGear.talk first, so the
-- hint rides on it (wrapped at start-up, when every script is loaded).
SpireLootHint = SpireLootHint or {}
SpireLootHint.BUYERS = { ["Trader Osric"] = true, ["Housekeeper Mirelle"] = true, ["Outfitter Rhosyn"] = true }
SpireLootHint.EVERY = 900 -- seconds between two hints to one player
SpireLootHint.LINE = "I don't buy what monsters drop. Trader Osric does: upstairs in the Hearth's bank, beside Banker Tolliver."
-- Highrest's shops (Floor 2) point to the floor's own buyer, not down the tower to Osric (seen in the client on the
-- Floor 2 first walk, 2026-12-08: Runewright Tesk sent a climber "upstairs in the Hearth's bank")
SpireLootHint.LINE2 = "I don't buy what monsters drop. Outfitter Rhosyn does: the outfitter and tailor's shop on Winch Lane."
SpireLootHint.last = SpireLootHint.last or {}

function SpireLootHint.lineFor(npcName)
	local hr = SpireHighrest and SpireHighrest.PEOPLE
	if hr and hr[npcName] then
		return SpireLootHint.LINE2
	end
	return SpireLootHint.LINE
end

-- Pure-ish: the first creature-loot item the player carries, or nil
function SpireLootHint.carried(player)
	for id in pairs(SpireMaterials and SpireMaterials.where or {}) do
		if player:getItemCount(id) > 0 then
			return id
		end
	end
end

-- Returns true when it said the line (the shop's own answer still follows)
function SpireLootHint.talk(npc, handler, player, msg, npcName)
	if SpireLootHint.BUYERS[npcName] then
		return false
	end
	local lower = (msg or ""):lower()
	if not (lower:find("trade", 1, true) or lower:find("sell", 1, true)) then
		return false
	end
	local pid = player:getId()
	local t = os.time()
	if (SpireLootHint.last[pid] or 0) + SpireLootHint.EVERY > t or not SpireLootHint.carried(player) then
		return false
	end
	SpireLootHint.last[pid] = t
	handler:say(SpireLootHint.lineFor(npcName), npc, player)
	return true
end
SpireCleanup.add(function(pid) SpireLootHint.last[pid] = nil end)

-- "trade" is a keyword the NPC library answers itself (it never reaches SpireGear.talk, seen in the client
-- 2026-12-07), so the hint also follows every shop window opened by NpcHandler:tradeRequest.
function SpireLootHint.afterTrade(handler, npc, player)
	local p = Player(player)
	if p and npc and npc.isMerchant and npc:isMerchant() then
		SpireLootHint.talk(npc, { say = function(_, text, n, pl) handler:say(text, n, pl, 1500) end }, p, "trade", npc:getName())
	end
end

local startup = GlobalEvent("SpireLootHintStartup")
function startup.onStartup()
	if not SpireLootHint.tradeWrapped and NpcHandler and NpcHandler.tradeRequest then
		SpireLootHint.tradeWrapped = true
		local trade = NpcHandler.tradeRequest
		NpcHandler.tradeRequest = function(self, npc, player, message, ...)
			local r = { trade(self, npc, player, message, ...) }
			pcall(SpireLootHint.afterTrade, self, npc, player)
			return unpack(r)
		end
	end
	if not SpireLootHint.wrapped and SpireGear and SpireGear.talk then
		SpireLootHint.wrapped = true
		local talk = SpireGear.talk
		SpireGear.talk = function(npc, handler, player, msg, npcName, ...)
			pcall(SpireLootHint.talk, npc, handler, player, msg, npcName)
			return talk(npc, handler, player, msg, npcName, ...)
		end
	end
	return true
end
startup:register()
