-- WA6 Ascension (docs/superpowers/specs/2026-11-27-weapon-review.md 5.2; Jay, Q112: "for now im leaning b"; the
-- qualities design section 7). An awakened weapon carried to the boss of the floor above its own, at familiarity 10 and
-- bonded to its holder, by a holder who is on the boss's credit list and dealt at least 10% of its damage, ascends:
--   * its name becomes "<awakened name>, Ascended" and its holder's name is carved in it for good;
--   * it becomes as strong as a Fine weapon two floors above its own (one step below the best quality there) and gets
--     a perk only ascended weapons have: its holder's hits come about 5% sooner (SpireGear.power, gear_data.lua);
--   * a small sparkle on its hits; the title Unbroken; a server-wide announcement; a record of every ascension
--     (kv "spirebound-ascensions", for the Discoveries page and the website);
--   * once, at the Weaponsmith, it can be laid to rest: a house trophy that is never wielded again, and the weapon in
--     hand gains 2 familiarity levels.
-- Once per weapon, one floor up. The live switch stays off until the real Floor 2 boss (Floor 1 first, Jay 2026-11-26);
-- tests use a GM-spawned stand-in boss (SpireAscension.standIn).
SpireAscension = SpireAscension or { standIns = {} }
local A = SpireAscension
A.LIVE = false
A.TITLE = "Unbroken"
A.KV = "spirebound-ascensions"

-- Pure: may this weapon state ascend at a boss of bossFloor? guid = the holder's database id, share = the holder's
-- share of the boss's damage (0 to 1), credited = on the boss's credit list. Returns true, or false and why.
function A.check(s, bossFloor, guid, share, credited)
	if not s or s.kind ~= "weapon" or s.shop then
		return false, "no weapon in hand"
	end
	if s.ascended then
		return false, "already ascended"
	end
	if s.floor ~= (bossFloor or 0) - 1 then
		return false, "not a weapon of the floor below"
	end
	if not (SpireGearData.ascend and SpireGearData.ascend[s.floor]) then
		return false, "weapons of this floor can't ascend yet"
	end
	if not s.awakened then
		return false, "not awakened"
	end
	if (s.fam or 0) < 10 then
		return false, "familiarity below 10"
	end
	if guid == nil or s.bond ~= guid then
		return false, "not bonded to its holder"
	end
	if not credited then
		return false, "not on the credit list"
	end
	if (share or 0) < SpireGearData.ASCEND_SHARE then
		return false, "less than 10% of the boss's damage"
	end
	return true
end

-- Pure: each fighter's share of a boss's damage, from the engine's damage map. nameOf(cid) -> a player's name (summons
-- count as their owner) or nil.
function A.shares(damageMap, nameOf)
	local byName, total = {}, 0
	for cid, d in pairs(damageMap or {}) do
		local amount = type(d) == "table" and (d.total or 0) or (tonumber(d) or 0)
		total = total + amount
		local name = nameOf(cid)
		if name and amount > 0 then
			byName[name] = (byName[name] or 0) + amount
		end
	end
	for name, n in pairs(byName) do
		byName[name] = total > 0 and n / total or 0
	end
	return byName
end

local function seasonNumber()
	return SpireSeason and SpireSeason.current and SpireSeason.current() or 1
end

-- Ascend the weapon (the checks have passed): name, carving, Fine quality and the floor-up numbers, the title, the
-- record and the announcement. Returns the weapon's new name.
function A.ascend(item, player, bossFloor, bossName)
	local d = SpireGear.defOf(item)
	item:setCustomAttribute(SpireGear.A_ASC, bossFloor)
	item:setCustomAttribute(SpireGear.A_ASC_BY, string.format("Ascended by %s at the Floor %d boss, Season %d.", player:getName(),
		bossFloor, seasonNumber()))
	if SpireOldCopies and SpireOldCopies.fix then
		SpireOldCopies.fix(item) -- WA9: it becomes its ascended item (its own picture), keeping every mark
	end
	SpireGear.setState(item, { quality = "fine" })
	player:kv():scoped("spirebound-titles"):set(A.TITLE, os.time())
	local record = kv.scoped(A.KV)
	local list = record:get("list") or {}
	table.insert(list, { name = player:getName(), weapon = (d.awakenedName or d.name), floor = bossFloor, boss = bossName,
		season = seasonNumber(), at = os.time() })
	record:set("list", list)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Your %s ascends! Your name is carved in it, and you are %s now.",
		d.awakenedName or d.name, A.TITLE))
	Game.broadcastMessage(string.format("%s brought the %s to the top of Floor %d!", player:getName(), d.awakenedName or d.name,
		bossFloor), MESSAGE_EVENT_ADVANCE)
	return item:getName()
end

-- A boss of bossFloor died: every credited fighter whose weapon in hand qualifies ascends it. shares = A.shares(...).
-- find = Player (or a stand-in finder for tests). Returns { [name] = new weapon name } for those who ascended.
function A.onBossKill(bossName, bossFloor, credit, shares, find)
	find = find or Player
	local out = {}
	local listed = {}
	for _, name in ipairs(credit or {}) do
		listed[name] = true
	end
	for _, name in ipairs(credit or {}) do
		local p = find(name)
		local item = p and SpireGear.mainWeapon(p)
		if item then
			local ok = A.check(SpireGear.state(item), bossFloor, p.getGuid and p:getGuid(), (shares or {})[name], listed[name])
			if ok then
				out[name] = A.ascend(item, p, bossFloor, bossName)
			end
		end
	end
	return out
end

local function nameOf(cid)
	local c = Creature(cid)
	local p = c and (c:getPlayer() or (c:getMaster() and c:getMaster():getPlayer()))
	return p and p:getName() or nil
end

-- the real bosses' death path (scripts/spirebound/bosses_floor1.lua) calls this for every boss kill
function A.onBossDeath(creature, bossFloor, credit)
	if not A.LIVE and not A.standIns[creature:getId()] then
		return {}
	end
	return A.onBossKill(creature:getName(), bossFloor, credit, A.shares(creature:getDamageMap(), nameOf))
end

-- A GM-spawned stand-in boss for tests: any monster, counted as the boss of bossFloor. Everyone who dealt damage is on
-- its credit list (the 10% rule still applies).
local standInDeath = CreatureEvent("SpireAscensionStandIn")
function standInDeath.onDeath(creature)
	local floor = A.standIns[creature:getId()]
	if floor then
		local shares = A.shares(creature:getDamageMap(), nameOf)
		local credit = {}
		for name, _ in pairs(shares) do
			table.insert(credit, name)
		end
		table.sort(credit)
		A.lastStandIn = { credit = credit, shares = shares, ascended = A.onBossKill(creature:getName(), floor, credit, shares) }
		A.standIns[creature:getId()] = nil
	end
	return true
end
standInDeath:register()

function A.standIn(monster, bossFloor)
	A.standIns[monster:getId()] = bossFloor
	monster:registerEvent("SpireAscensionStandIn")
end

-- ---------------------------------------------------------------- the sparkle on an ascended weapon's hits
if not A.dealtWrapped and SpireGear.onDealtPerk then
	A.dealtWrapped = true
	local dealt = SpireGear.onDealtPerk
	SpireGear.onDealtPerk = function(attacker, target, amount)
		local out = dealt(attacker, target, amount)
		local player = attacker and attacker:getPlayer()
		if player and out ~= 0 then
			local item = SpireGear.mainWeapon(player)
			if item and item:getCustomAttribute(SpireGear.A_ASC) then
				target:getPosition():sendMagicEffect(CONST_ME_MAGIC_BLUE)
			end
		end
		return out
	end
end

-- ---------------------------------------------------------------- laid to rest at the Weaponsmith (once per weapon)
local function findAscended(container, out)
	for i = 0, container:getSize() - 1 do
		local it = container:getItem(i)
		if it then
			local s = SpireGear.state(it)
			if s and s.ascended and not s.rested then
				table.insert(out, it)
			end
			if it:isContainer() then
				findAscended(it, out)
			end
		end
	end
	return out
end

-- Pure: the familiarity points that give `level` on a weapon of `floor` (0 for level 0)
function A.pointsFor(level, floor)
	local T = SpireGearData.FAMILIARITY_POINTS[floor] or SpireGearData.FAMILIARITY_POINTS[1]
	return level <= 0 and 0 or T[math.min(level, #T)]
end

-- The ascended weapon carried in the backpack becomes a house trophy; the weapon in hand gains 2 familiarity levels.
-- Returns true, or false and what to tell the player.
function A.layToRest(player, ascended, current)
	if not ascended then
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		ascended = bp and findAscended(bp, {})[1]
	end
	if not ascended then
		return false, "Bring me an ascended weapon in your backpack, and hold the weapon you fight with now."
	end
	current = current or SpireGear.mainWeapon(player)
	local cs = current and SpireGear.state(current)
	if not cs or cs.ascended or cs.shop then
		return false, "Hold the weapon you fight with now; the ascended one goes in your backpack."
	end
	ascended:setCustomAttribute(SpireGear.A_REST, 1)
	SpireGear.setState(ascended, {})
	local level = math.min(10, cs.fam + SpireGearData.ASCEND_REST_FAM)
	SpireGear.setState(current, { famPoints = math.max(cs.famPoints, A.pointsFor(level, cs.floor)) })
	return true, string.format("There. %s rests now: hang it in your house. And your %s knows your hand better already.",
		ascended:getName(), current:getName())
end

local asking = {} -- player id -> true while the Weaponsmith waits for a yes
function A.talk(npc, handler, player, msg)
	if not player or not msg or msg:sub(1, 1) == "!" then
		return false
	end
	local lower = msg:lower()
	if MsgContains(lower, "rest") then
		asking[player:getId()] = true
		handler:say("Lay an ascended weapon to rest? It becomes a trophy for your house and is never wielded again, and the "
			.. "weapon in your hand learns two familiarity levels at once. Hold the weapon you fight with now, keep the "
			.. "ascended one in your backpack, and say {yes}.", npc, player)
		return true
	end
	if asking[player:getId()] and MsgContains(lower, "yes") then
		asking[player:getId()] = nil
		local _, text = A.layToRest(player)
		handler:say(text, npc, player)
		return true
	end
	asking[player:getId()] = nil
	return false
end

-- the Weaponsmith's own talk (scripts/spirebound/gear.lua) loads after this file: wrap it once the server is up
local wrap = GlobalEvent("SpireAscensionTalk")
function wrap.onStartup()
	if not A.talkWrapped and SpireGear.talk then
		A.talkWrapped = true
		local talk = SpireGear.talk
		SpireGear.talk = function(npc, handler, player, msg, npcName)
			if npcName == "Weaponsmith Garrick" and A.talk(npc, handler, player, msg) then
				return true
			end
			return talk(npc, handler, player, msg, npcName)
		end
	end
	return true
end
wrap:register()
