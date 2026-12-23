-- The Arbiter, version 2, game side of step 6 (roadmap AI2i; rules: lib/spirebound/arbiter_workshop.lua).
-- One-of-a-kind monsters for lone hunters (a moment, through the attention budget), their trophies and the Hall's
-- records, and the Arbiter's own bounties (posted on the notice board, paid from the economy table).

local A = SpireArbiter

local function now()
	return os.time()
end

local FAST = os.getenv("SPIRE_ARBITER_FAST") == "1"

A.ones = A.ones or {} -- monster id -> { name, traits = { set }, list, level, ground, hurt }

local function has(one, trait)
	return one.traitSet[trait] == true
end

local function nearSpot(pos, dist)
	for _ = 1, 24 do
		local a = math.random() * 2 * math.pi
		local p = Position(pos.x + math.floor(math.cos(a) * dist + 0.5), pos.y + math.floor(math.sin(a) * dist + 0.5), pos.z)
		if A.walkable(p) then
			return p
		end
	end
end

-- Send a one-of-a-kind to a lone hunter. Returns the line said, or nil (nothing fitted).
function A.sendOneOfAKind(p)
	local name = A.pickName(A.usedNames())
	if not name then
		return nil
	end
	local g = A.oneOfAKindGround(p:getLevel(), SpireWilds.grounds, 1)
	local d = g and A.deepSpot(g)
	local kind = d and d.group[1][1]
	local spot = kind and nearSpot(p:getPosition(), 4)
	local m = spot and Game.createMonster(kind, spot, true, true)
	if not m then
		return nil
	end
	local traits = A.pickTraits(math.random(), math.random())
	local set = {}
	for _, t in ipairs(traits) do
		set[t] = true
	end
	pcall(m.setName, m, name)
	m:setMaxHealth(m:getMaxHealth() * A.WORKSHOP.healthTimes)
	m:addHealth(m:getMaxHealth())
	m:setSkull(SKULL_RED)
	if set.swift then
		m:changeSpeed(m:getBaseSpeed())
	end
	m:registerEvent("SpireArbiterOneHurt")
	local id = m:getId()
	A.ones[id] = { name = name, kind = kind, traits = traits, traitSet = set, level = p:getLevel(), ground = g.id, hunter = p:getName() }
	db.query(string.format("INSERT INTO `arbiter_hall` (`name`, `monster`, `traits`, `ground`, `level`, `at`) VALUES (%s, %s, %s, %s, %d, %d)",
		db.escapeString(name), db.escapeString(kind), db.escapeString(table.concat(traits, ",")), db.escapeString(A.groundAt(spot) or g.id), p:getLevel(), now()))
	m:say(string.format("I am %s. There is only one of me.", name), TALKTYPE_MONSTER_YELL)
	logger.info("[Spirebound] Arbiter one-of-a-kind {} ({}, {}) for {} (level {})", name, kind, table.concat(traits, "+"), p:getName(), p:getLevel())
	-- the glow, and it leaves after ten minutes
	local function glow(n)
		local c = Creature(id)
		if not c or not A.ones[id] then
			return
		end
		if n <= 0 then
			c:getPosition():sendMagicEffect(CONST_ME_POFF)
			c:remove()
			db.query(string.format("UPDATE `arbiter_hall` SET `outcome` = 'escaped', `ended` = %d WHERE `name` = %s", now(), db.escapeString(name)))
			logger.info("[Spirebound] Arbiter one-of-a-kind {} got away", name)
			A.ones[id] = nil
			return
		end
		c:getPosition():sendMagicEffect(CONST_ME_MAGIC_RED)
		addEvent(glow, 5000, n - 1)
	end
	addEvent(glow, 5000, math.floor(A.WORKSHOP.leaves / 5))
	local titles = {}
	for _, t in ipairs(traits) do
		table.insert(titles, A.TRAITS[t].title .. " (" .. A.TRAITS[t].text .. ")")
	end
	local line = string.format("The Arbiter sends you something that will never exist again: %s, a %s, %s. Ten minutes, then it is gone.", name, kind:lower(),
		table.concat(titles, ", "))
	p:sendTextMessage(MESSAGE_EVENT_ADVANCE, line)
	return line
end

-- the traits in a fight
local hurt = CreatureEvent("SpireArbiterOneHurt")
function hurt.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local one = A.ones[creature:getId()]
	if not one or primaryDamage >= 0 then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	if has(one, "howling") and not one.howled then
		one.howled = true
		creature:say("A howl answers from the trees.", TALKTYPE_MONSTER_SAY)
		for _ = 1, 3 do
			Game.createMonster(one.kind, creature:getPosition(), true, false)
		end
	end
	if has(one, "stoneskin") then
		primaryDamage = math.ceil(primaryDamage / 2)
		secondaryDamage = math.ceil(secondaryDamage / 2)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hurt:register()

-- its blows: venom and leeching (registered on every player)
local struck = CreatureEvent("SpireArbiterOneStrikes")
function struck.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	local one = attacker and A.ones[attacker:getId()]
	if one and primaryDamage < 0 and creature:isPlayer() then
		if has(one, "venomous") then
			local c = Condition(CONDITION_POISON)
			c:setParameter(CONDITION_PARAM_DELAYED, true)
			c:addDamage(6, 2000, -math.max(5, math.floor(-primaryDamage / 4)))
			creature:addCondition(c)
		end
		if has(one, "leeching") then
			attacker:addHealth(math.floor(-primaryDamage / 2))
		end
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
struck:register()

-- its loot: one more roll from its own table (Gilded: a purse of coins too)
local loot = EventCallback("SpireArbiterOneLoot")
function loot.monsterOnDropLoot(monster, corpse)
	local one = A.ones[monster:getId()]
	local owner = Player(corpse:getCorpseOwner())
	if not one or not owner then
		return
	end
	local mType = monster:getType()
	if mType then
		corpse:addLoot(mType:generateLootRoll({ factor = 1, gut = false }, {}, owner))
	end
	if has(one, "gilded") then
		corpse:addItem(3035, math.max(1, math.floor(one.level / 2))) -- platinum: about 50 gold a level
	end
end
loot:register()

-- the kill: the trophy, the Hall, a line for everyone
SpireKills.on("arbiter_workshop", function(player, target)
	local id = target:getId()
	local one = A.ones[id]
	if one then
		A.ones[id] = nil
		local t = now()
		local trophy = player:addItem(A.WORKSHOP.trophyItem, 1)
		if trophy then
			local text = A.trophyText(one.name, one.traits, player:getName(), t)
			trophy:setAttribute(ITEM_ATTRIBUTE_DESCRIPTION, text)
			pcall(trophy.setAttribute, trophy, ITEM_ATTRIBUTE_NAME, "trophy of " .. one.name)
		end
		db.query(string.format("UPDATE `arbiter_hall` SET `outcome` = 'killed', `killer` = %s, `ended` = %d WHERE `name` = %s",
			db.escapeString(player:getName()), t, db.escapeString(one.name)))
		Game.broadcastMessage(string.format("Recorded: %s brought down %s, the one-of-a-kind. There will never be another.", player:getName(), one.name),
			MESSAGE_EVENT_ADVANCE)
		logger.info("[Spirebound] Arbiter one-of-a-kind {} slain by {} (trophy {})", one.name, player:getName(), trophy and "given" or "not given")
	end
	-- the Arbiter's bounty
	local b = A.bounty
	if b and b.status == "open" and target:getName() == b.monster and A.groundAt(target:getPosition()) == b.ground then
		b.done = b.done + 1
		b.by[player:getGuid()] = (b.by[player:getGuid()] or 0) + 1
		b.names[player:getGuid()] = player:getName()
		db.query(string.format("UPDATE `arbiter_bounties` SET `done` = %d WHERE `id` = %d", b.done, b.id))
		if b.done >= b.wanted then
			A.finishBounty()
		end
	end
end)

-- The one-of-a-kind as a moment: rarer than Noticed, for a lone hunter far out, through the attention budget
local check = GlobalEvent("SpireArbiterOneOfAKind")
function check.onThink(interval)
	local ok, err = pcall(function()
		if A.paused() or A.rungOf("oneofakind", A.trustOverrides()) < 3 then
			return
		end
		local t = now()
		local chance = tonumber(A.state("oneofakind_chance") or "") or (A.clampChance(A.state("noticed_chance")) * A.WORKSHOP.share)
		for _, p in ipairs(A.climbers()) do
			local pos = p:getPosition()
			local g = A.groundAt(pos) and A.ground(A.groundAt(pos))
			local info = { level = p:getLevel(), zone = SpirePvP.zoneAt(pos), guarded = g and g.guarded or false, aloneSince = A.alone[p:getGuid()],
				lastFight = A.fought[p:getGuid()], lastNoticedDay = nil }
			if FAST and info.aloneSince then
				info.aloneSince = info.aloneSince - A.NOTICED.lonely -- fast test servers: alone counts at once
			end
			if A.noticedEligible(info, t, math.floor(t / 86400)) and math.random() < chance then
				A.wantMoment(p, "oneofakind", A.sendOneOfAKind)
			end
		end
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter one-of-a-kind check failed: {}", tostring(err))
	end
	return true
end
check:interval((FAST and 20 or 60) * 1000)
check:register()

-- The Arbiter's bounties ----------------------------------------------------------------------------------------
A.bounty = A.bounty or nil

local function taskFor(monster)
	for _, t in ipairs(SpireTasks.floorList or {}) do
		if t.monster == monster then
			return t
		end
	end
end

-- the most under-used Floor 1 ground that suits someone online (or the current arc's ground)
function A.bountyGround()
	if A.arc and A.arc.stage >= 1 then
		return A.arc.ground, "the current arc"
	end
	local levels = {}
	for _, p in ipairs(A.climbers()) do
		table.insert(levels, p:getLevel())
	end
	local minutes = {}
	local q = db.storeQuery("SELECT `ground`, SUM(`player_minutes`) AS `m` FROM `arbiter_ground_hours` WHERE `hour` >= " .. (now() - 86400) .. " GROUP BY `ground`")
	if q then
		repeat
			minutes[Result.getString(q, "ground")] = Result.getNumber(q, "m")
		until not Result.next(q)
		Result.free(q)
	end
	local best, bestM
	for _, g in ipairs(SpireWilds.grounds) do
		local monster = g.spots and g.spots[1] and g.spots[1].group[1][1]
		if A.floorOf(g.id) == 1 and A.suits(g, levels) > 0 and monster and taskFor(monster) then
			local m = minutes[g.id] or 0
			if not best or m < bestM then
				best, bestM = g, m
			end
		end
	end
	return best and best.id, best and string.format("under-used: %d player-minutes in a day", bestM)
end

function A.postBounty(force)
	if A.bounty and A.bounty.status == "open" then
		return nil, "a bounty is already posted"
	end
	if not force and (A.paused() or A.rungOf("bounties", A.trustOverrides()) < 3) then
		return nil, "bounties are not on the act rung"
	end
	local gid, why = A.bountyGround()
	local g = gid and A.ground(gid)
	local monster = g and g.spots[1].group[1][1]
	local task = monster and taskFor(monster)
	if not task then
		return nil, "no ground for a bounty"
	end
	local wanted = FAST and 8 or math.max(10, math.floor(task.count * A.WORKSHOP.bountyShare + 0.5))
	local pay = A.bountyPay(task, wanted, A.dial("bounty"))
	local hours = A.WORKSHOP.bountyHours
	local untilTime = now() + (FAST and 600 or hours * 3600)
	db.query(string.format("INSERT INTO `arbiter_bounties` (`at`, `ground`, `monster`, `wanted`, `pay`, `until_time`, `why`) VALUES (%d, %s, %s, %d, %d, %d, %s)",
		now(), db.escapeString(gid), db.escapeString(monster), wanted, pay, untilTime, db.escapeString(why or "")))
	local id = 0
	local q = db.storeQuery("SELECT MAX(`id`) AS `id` FROM `arbiter_bounties`")
	if q then
		id = Result.getNumber(q, "id")
		Result.free(q)
	end
	A.bounty = { id = id, ground = gid, monster = monster, wanted = wanted, done = 0, pay = pay, untilTime = untilTime, status = "open", by = {}, names = {} }
	A.setState("bounty_last", now())
	local line = string.format("The ledger wants %d %s culled %s within %d hours. %d gold, shared by kills.", wanted, A.plural(monster, wanted), SpireWords.at(g.title), hours, pay)
	A.bounty.line = line
	Game.broadcastMessage(line, MESSAGE_EVENT_ADVANCE)
	A.recordMove("bounty", id, "", string.format("%d %s at %s for %d gold", wanted, monster, gid, pay), why)
	logger.info("[Spirebound] Arbiter bounty {} posted: {} {} at {} for {} gold ({}; task {} kills for {} gold)", id, wanted, monster, gid, pay, why or "",
		task.count, task.gold)
	return A.bounty
end

-- Pure: a monster's name for a count (first-hours playtest, 2026-12-23: "The ledger wants 38 Field Rat culled").
function A.plural(name, n)
	if n == 1 then
		return name
	end
	local lower = name:lower()
	if lower:sub(-3) == "man" then
		return name:sub(1, -3) .. "en" -- Bandit Crossbowman -> Bandit Crossbowmen
	elseif lower:sub(-4) == "wolf" then
		return name:sub(1, -2) .. "ves" -- Meadow Wolf -> Meadow Wolves
	elseif lower:match("[^aeiou]y$") then
		return name:sub(1, -2) .. "ies"
	elseif lower:match("[sxz]$") or lower:match("[cs]h$") then
		return name .. "es"
	end
	return name .. "s"
end

function A.finishBounty()
	local b = A.bounty
	local split = A.bountySplit(b.pay, b.by)
	local paid = {}
	for guid, amount in pairs(split) do
		local p = Player(guid)
		if p then
			SpireGive.gold(p, amount)
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("The Arbiter's bounty is met. Your share: %d gold.", amount))
		else
			db.query(string.format("UPDATE `players` SET `balance` = `balance` + %d WHERE `id` = %d", amount, guid))
		end
		table.insert(paid, string.format("%s %d", b.names[guid] or guid, amount))
	end
	b.status = "paid"
	db.query(string.format("UPDATE `arbiter_bounties` SET `status` = 'paid', `paid_to` = %s WHERE `id` = %d", db.escapeString(table.concat(paid, ", "):sub(1, 255)), b.id))
	Game.broadcastMessage(string.format("Recorded: the bounty on %s %s is met. %d gold paid by the Arbiter.", b.monster, SpireWords.at(A.ground(b.ground).title), b.pay), MESSAGE_EVENT_ADVANCE)
	logger.info("[Spirebound] Arbiter bounty {} finished and paid: {}", b.id, table.concat(paid, ", "))
	if A.arc and A.arc.ground == b.ground then
		A.arcBounties = (A.arcBounties or 0) + 1 -- a finished bounty answers the arc
	end
	A.bounty = nil
end

A.undoers.bounty = function(m)
	local b = A.bounty
	if b and tostring(b.id) == m.target then
		db.query("UPDATE `arbiter_bounties` SET `status` = 'cancelled' WHERE `id` = " .. b.id)
		A.bounty = nil
		return "Undone: the bounty was taken down."
	end
	return "That bounty is no longer posted."
end

local bountyTick = GlobalEvent("SpireArbiterBounties")
function bountyTick.onThink(interval)
	local ok, err = pcall(function()
		local t = now()
		local b = A.bounty
		if b and b.status == "open" and t >= b.untilTime then
			db.query("UPDATE `arbiter_bounties` SET `status` = 'expired' WHERE `id` = " .. b.id)
			logger.info("[Spirebound] Arbiter bounty {} expired ({} of {})", b.id, b.done, b.wanted)
			A.bounty = nil
		end
		local last = tonumber(A.state("bounty_last") or "") or 0
		if not A.bounty and A.onlineCount() > 0 and t - last >= (FAST and 60 or A.WORKSHOP.bountyEvery) and A.state("bounties_auto") ~= "off" then
			A.postBounty(false)
		end
	end)
	if not ok then
		logger.error("[Spirebound] Arbiter bounty tick failed: {}", tostring(err))
	end
	return true
end
bountyTick:interval((FAST and 20 or 60) * 1000)
bountyTick:register()

local login = CreatureEvent("SpireArbiterWorkshopLogin")
function login.onLogin(player)
	player:registerEvent("SpireArbiterOneStrikes")
	return true
end
login:register()

local startup = GlobalEvent("SpireArbiterWorkshopStartup")
function startup.onStartup()
	A.createTables7()
	-- a one-of-a-kind still walking when the server stopped got away
	db.query("UPDATE `arbiter_hall` SET `outcome` = 'escaped', `ended` = " .. now() .. " WHERE `outcome` = 'walking'")
	local q = db.storeQuery("SELECT `id`, `ground`, `monster`, `wanted`, `done`, `pay`, `until_time` FROM `arbiter_bounties` WHERE `status` = 'open' ORDER BY `id` DESC LIMIT 1")
	if q then
		A.bounty = { id = Result.getNumber(q, "id"), ground = Result.getString(q, "ground"), monster = Result.getString(q, "monster"),
			wanted = Result.getNumber(q, "wanted"), done = Result.getNumber(q, "done"), pay = Result.getNumber(q, "pay"),
			untilTime = Result.getNumber(q, "until_time"), status = "open", by = {}, names = {} }
		Result.free(q)
	end
	-- the notice board shows the Arbiter's bounty
	if SpireNoticeText then
		local board = SpireNoticeText
		function SpireNoticeText()
			local text = board()
			local b = A.bounty
			if b and b.status == "open" then
				text = text .. string.format("\nThe Arbiter's bounty: %d %s in %s (%d of %d done), %d gold shared by kills.", b.wanted, b.monster,
					A.ground(b.ground).title, b.done, b.wanted, b.pay)
			end
			return text
		end
	end
	return true
end
startup:register()
