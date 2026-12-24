-- Hireable companions (roadmap AI4; design docs/superpowers/specs/2026-12-21-hireable-companions-design.md; Jay took
-- the recommendations on Q163 and Q164, 2026-12-22). Numbers: companion_data.lua (tools/gen_companions.py).
--
-- A companion is a summoned creature with its hirer as master. Up to two at once, for a party of one or two real
-- players, for an hour of the hirer's time with them. It follows its hirer, fights what its hirer fights and leaves
-- when the hour runs out, when it falls, when its hirer dies or says !dismiss. While its hirer is in town, in a boss
-- room or hall, the Oathroom, a PvP place, a party of three or more real players, fighting a player or under the
-- cavebot, it waits (the town and boss rooms: it is gone and comes back after, its time kept; the cavebot and a player
-- fight: it stands idle). Logged-out time does not count. Its hits are dealt as its hirer's (so the engine never halves
-- or splits the kill's experience), it never touches a boss, a hidden beast or a one-of-a-kind monster, never a player,
-- and players can't hurt it. Each companion takes a party member's share of the experience, which is lost.
SpireCompanions = SpireCompanions or {}
local SC = SpireCompanions
SC.WINDOW = 7611
SC.hires = SC.hires or {}     -- hirer guid -> { { role, left, cid } }
SC.body = SC.body or {}       -- companion creature id -> { guid, role }
SC.testMode = SC.testMode or {} -- (tests) guid -> fixed answers
SC.KV = "spirebound-companions"
SC.NO_ZONES = { town = true, bossroom = true, arena = true, siege = true, deadzone = true, contested = true }

local function D()
	return SpireCompanionData
end
local unpack = table.unpack or unpack

-- ---------------------------------------------------------------- pure rules
function SC.row(level)
	local d = D()
	return d.levels[math.max(1, math.min(d.MAX_LEVEL, level or 1))]
end

function SC.price(level)
	return SC.row(level).price
end

-- health, lowest and highest hit of a role at the hirer's level
function SC.stats(level, role)
	local r = SC.row(level)[role]
	return { hp = r[1], lo = r[2], hi = r[3] }
end

-- Jay, 2026-12-23, Q192 (b): a hire ends a real day after it was paid for, out or waiting, so a companion hired cheap
-- at a low level is not kept for when its hirer is much higher (the price is the hirer's level's)
SC.HIRE_LIFE = 24 * 3600

-- what each real player keeps of their share of a kill's experience
function SC.expFactor(real, companions)
	if (companions or 0) <= 0 then
		return 1
	end
	return real / (real + companions)
end

-- info = { level, real, inParty, onAccount, money, waitReason }; returns ok, the line to say
function SC.mayHire(info)
	local d = D()
	if info.level < d.MIN_LEVEL then
		return false, string.format("Companions are for climbers of level %d and up.", d.MIN_LEVEL)
	end
	if info.real > d.MAX_REAL_PLAYERS then
		return false, "Your party already has three climbers or more. Companions are for those who would otherwise climb alone."
	end
	if info.inParty >= d.MAX_PER_PARTY then
		return false, string.format("Your party already has %d companions, the most it may have.", d.MAX_PER_PARTY)
	end
	if info.onAccount >= d.MAX_PER_ACCOUNT then
		return false, string.format("Your account's characters already have %d companions between them.", d.MAX_PER_ACCOUNT)
	end
	if info.money < SC.price(info.level) then
		return false, string.format("An hour of a companion costs %d gold at your level.", SC.price(info.level))
	end
	return true
end

-- where a companion may be: nil, or why it waits ("town", "boss", "pvp", "oathroom")
function SC.placeReason(pos, pz)
	if pz then
		return "town"
	end
	local zone = SpirePvP.zoneAt(pos) -- boss rooms and towns win over any wider zone (lib/spirebound/pvp.lua)
	if zone == "bossroom" then
		return "boss"
	elseif zone == "town" then
		return "town"
	elseif SC.NO_ZONES[zone] then
		return "pvp"
	end
	local a, b = WorldPoints and WorldPoints.oath_nw, WorldPoints and WorldPoints.oath_se
	if a and b and pos.z == a.z and pos.x >= a.x and pos.x <= b.x and pos.y >= a.y and pos.y <= b.y then
		return "oathroom"
	end
	return nil
end

-- a monster a companion may fight: not a boss, not a hidden beast, not a one-of-a-kind, never a player or a summon
function SC.mayFight(target)
	if not target or not target:isMonster() or target:getMaster() then
		return false
	end
	local name = target:getName()
	if D().barred[name] then
		return false
	end
	if SpireBoss and SpireBoss.defs and SpireBoss.defs[name] then
		return false
	end
	local mt = MonsterType(name)
	if mt and mt.isRewardBoss and mt:isRewardBoss() then
		return false
	end
	if SpireTrophies and SpireTrophies.byBoss and SpireTrophies.byBoss(name) ~= nil then
		return false
	end
	if SpireArbiter and SpireArbiter.ones and SpireArbiter.ones[target:getId()] ~= nil then
		return false
	end
	return true
end

-- a boss, hidden beast or one-of-a-kind within 8 tiles: the engine would let a summon stand beside it (its master's
-- target) and let it draw the boss's attacks, so companions step away instead (Jay, Q164: "keep companions barred from
-- all bosses")
SC.BOSS_RANGE = 8
function SC.bossNear(pos)
	local r = SC.BOSS_RANGE
	for _, c in ipairs(SpireSpells.around(pos, r) or {}) do
		if c:isMonster() and not c:getMaster() and not SC.body[c:getId()] and not SC.mayFight(c) then
			return true
		end
	end
	return false
end

-- A fallen companion comes back after FALL_WAIT seconds with the rest of its hour (the lead's call, 2026-12-22, Jay can
-- veto); one that has fallen FALL_LIMIT times within FALL_WINDOW seconds waits FALL_LONG instead. Its time does not run
-- while it is down. Records the fall in h.falls. Returns the wait.
SC.FALL_WAIT, SC.FALL_LONG, SC.FALL_LIMIT, SC.FALL_WINDOW = 120, 300, 3, 600
SC.LEASH = 3            -- beats (2 s each) a striker or shieldbearer chases a monster that keeps away
SC.SELF_HEAL_BELOW = 0.4 -- the mender heals itself below this share of its health
function SC.fallWait(h, now)
	local recent = {}
	for _, t in ipairs(h.falls or {}) do
		if now - t < SC.FALL_WINDOW then
			table.insert(recent, t)
		end
	end
	table.insert(recent, now)
	h.falls = recent
	return #recent >= SC.FALL_LIMIT and SC.FALL_LONG or SC.FALL_WAIT
end

-- ---------------------------------------------------------------- the game side
local function line(kind, hirer)
	local list = D().lines[kind]
	return (list[math.random(#list)]:gsub("{hirer}", hirer and hirer:getName() or "climber"))
end

local function save(player)
	local list = {}
	for _, h in ipairs(SC.hires[player:getGuid()] or {}) do
		table.insert(list, { role = h.role, left = h.left, down = h.downUntil, falls = h.falls, expires = h.expires })
	end
	player:kv():scoped(SC.KV):set("hires", list)
end

local function load(player)
	local guid = player:getGuid()
	if not SC.hires[guid] then
		local list = {}
		for _, h in ipairs(player:kv():scoped(SC.KV):get("hires") or {}) do
			-- (a hire saved before Q192 had no end: it gets a day from now)
			local expires = h.expires or (os.time() + SC.HIRE_LIFE)
			if h.left and h.left > 0 and D().roles[h.role] and expires > os.time() then
				table.insert(list, { role = h.role, left = h.left, downUntil = h.down, falls = h.falls, expires = expires })
			end
		end
		SC.hires[guid] = list
	end
	return SC.hires[guid]
end

function SC.list(player)
	return load(player)
end

-- companions hired by this player that are out with them now
function SC.out(player)
	local out = {}
	for _, h in ipairs(load(player)) do
		local m = h.cid and Monster(h.cid)
		if m then
			table.insert(out, m)
		end
	end
	return out
end

local function realMembers(player)
	local party = player:getParty()
	if not party then
		return { player }
	end
	local list = { party:getLeader() }
	for _, m in ipairs(party:getMembers() or {}) do
		table.insert(list, m)
	end
	return list
end

-- companions hired by the player's party (out or waiting), and real players in it
function SC.partyCount(player)
	local n = 0
	local members = realMembers(player)
	for _, m in ipairs(members) do
		n = n + #load(m)
	end
	return n, #members
end

-- companions out with the party now (the experience share counts these)
function SC.partyOut(player)
	local n = 0
	for _, m in ipairs(realMembers(player)) do
		n = n + #SC.out(m)
	end
	return n
end

function SC.accountCount(player)
	local acc, n = player:getAccountId(), 0
	for _, p in ipairs(Game.getPlayers()) do
		if p:getAccountId() == acc then
			n = n + #load(p)
		end
	end
	return n
end

local function despawn(h, sayBye, hirer)
	local m = h.cid and Monster(h.cid)
	if m then
		if sayBye then
			m:say(line("bye", hirer), TALKTYPE_MONSTER_SAY)
		end
		m:getPosition():sendMagicEffect(CONST_ME_POFF)
		SC.body[m:getId()] = nil
		m:remove()
	end
	h.cid = nil
end

local function spawn(player, h, greet)
	local r = D().roles[h.role]
	local m = Game.createMonster(r.name, player:getPosition(), true, true)
	if not m then
		return nil
	end
	m:setMaster(player)
	local s = SC.stats(player:getLevel(), h.role)
	m:setMaxHealth(s.hp)
	m:addHealth(s.hp)
	m:registerEvent("SpireCompanionHurt")
	m:registerEvent("SpireCompanionDeath")
	h.cid = m:getId()
	SC.body[h.cid] = { guid = player:getGuid(), role = h.role }
	m:getPosition():sendMagicEffect(CONST_ME_TELEPORT)
	if greet then
		m:say(line("hello", player), TALKTYPE_MONSTER_SAY)
	end
	return m
end

-- Hire one companion of a role for an hour, paid now. Returns ok, the line to show.
function SC.hire(player, role)
	if not D().roles[role] then
		return false, "There is no such companion."
	end
	local inParty, real = SC.partyCount(player)
	local ok, why = SC.mayHire({ level = player:getLevel(), real = real, inParty = inParty,
		onAccount = SC.accountCount(player), money = player:getMoney() + player:getBankBalance() })
	if not ok then
		return false, why
	end
	local cost = SC.price(player:getLevel())
	if not player:removeMoneyBank(cost) then
		return false, string.format("An hour of a companion costs %d gold at your level.", cost)
	end
	local h = { role = role, left = D().HOUR, expires = os.time() + SC.HIRE_LIFE }
	table.insert(load(player), h)
	save(player)
	local where = SC.placeReason(player:getPosition(), Tile(player:getPosition()) and Tile(player:getPosition()):hasFlag(TILESTATE_PROTECTIONZONE))
	if not where then
		spawn(player, h, true)
	end
	if SpireArbiter and SpireArbiter.noteContent then
		pcall(SpireArbiter.noteContent, os.time(), "companion_hired", role)
	end
	return true, string.format("%s hired for an hour of your time with it, to use within a day (%d gold).%s Say !dismiss to send your companions away.",
		D().roles[role].name, cost, where and " It waits for you outside town and boss halls." or "")
end

-- End every hire of this player (on death, !dismiss)
function SC.dismissAll(player, sayBye)
	for _, h in ipairs(load(player)) do
		despawn(h, sayBye, player)
	end
	SC.hires[player:getGuid()] = {}
	save(player)
end

-- One beat for one hirer: time, where, follow, fight, heal, taunt. seconds = time since the last beat.
function SC.beat(player, seconds, now)
	local list = load(player)
	if #list == 0 then
		return
	end
	local pos = player:getPosition()
	local tile = Tile(pos)
	local wait = SC.placeReason(pos, tile and tile:hasFlag(TILESTATE_PROTECTIONZONE))
	local _, real = SC.partyCount(player)
	if real > D().MAX_REAL_PLAYERS then
		wait = "party"
	end
	if not wait and SC.bossNear(pos) then
		wait = "boss" -- Jay (Q164): companions are barred from all bosses: they step away while one is near
	end
	local idle = (SpireCavebot and SpireCavebot.blocksRewards and SpireCavebot.blocksRewards(player))
		or (SpirePvPLock and SpirePvPLock.isLocked and SpirePvPLock.isLocked(player))
	local changed = false
	for i = #list, 1, -1 do
		local h = list[i]
		local m = h.cid and Monster(h.cid)
		if h.cid and not m then -- the engine took it away (its hirer moved out of its sight): it comes back below.
			h.cid = nil         -- (one that fell has its hire ended by SpireCompanionDeath)
		end
		if wait then
			despawn(h, false, player)
			m = nil -- (exploit review 2026-12-23: the removed body still took time off the hire and struck one last blow)
		elseif h.left > 0 and not m and now >= (h.downUntil or 0) then
			m = spawn(player, h, h.downUntil ~= nil) -- back beside its hirer, not where it fell
			if m and h.downUntil then
				h.downUntil = nil
				changed = true
			end
		end
		if m then
			h.left = h.left - seconds
		end
		local spent = h.expires and now >= h.expires and h.left > 0
		if spent then -- Q192 (b): a real day after the hire, used or not
			h.left = 0
		end
		if h.left <= 0 then
			despawn(h, true, player)
			player:sendTextMessage(MESSAGE_EVENT_ADVANCE, spent and "Your companion's hire has run its day and ended. The Company Board can hire another."
				or "Your hired companion's hour is up. The Company Board can hire another.")
			table.remove(list, i)
			changed = true
		elseif m then
			SC.act(player, m, h, idle, now)
		end
	end
	if changed or (now % 30 < seconds) then
		save(player)
	end
end

local function near(a, b, range)
	local p, q = a:getPosition(), b:getPosition()
	return p.z == q.z and math.max(math.abs(p.x - q.x), math.abs(p.y - q.y)) <= range
end

SC.lastCast = SC.lastCast or {} -- creature id -> { heal = time, taunt = time }

function SC.act(player, m, h, idle, now)
	local st = SC.lastCast[m:getId()] or {}
	SC.lastCast[m:getId()] = st
	if not near(m, player, D().FOLLOW_RANGE) then
		m:teleportTo(player:getPosition(), true)
		st.catchups = (st.catchups or 0) + 1 -- (counted for the played checks: how often one fell behind)
	end
	if idle then
		pcall(function() m:setTarget(nil) end)
		return
	end
	local r = D().roles[h.role]
	local target = player:getTarget()
	if not SC.mayFight(target) then
		target = nil
	end
	if h.role == "mender" then
		-- its own heal at low health (the Mystic's heal_self row, read from the spell table), on its own cooldown
		local own = r.selfHeal and SC.spell(r.selfHeal)
		if own and m:getHealth() < m:getMaxHealth() * SC.SELF_HEAL_BELOW and now - (st.selfHeal or 0) >= math.max(own.cd or 1, 1) then
			m:addHealth(SC.healAmount(player:getLevel(), own))
			m:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
			st.selfHeal, st.selfHeals = now, (st.selfHeals or 0) + 1
		end
		local spell = r.heal and SC.spell(r.heal)
		if spell and now - (st.heal or 0) >= math.max(spell.cd or 1, 1) then
			local who, worst = nil, 0.9
			for _, c in ipairs({ player, unpack(SC.out(player)) }) do
				local frac = c:getHealth() / math.max(1, c:getMaxHealth())
				if frac < worst and near(m, c, 7) then
					who, worst = c, frac
				end
			end
			if who then
				local amount = SC.healAmount(player:getLevel(), spell)
				who:addHealth(amount)
				who:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
				st.heal = now
			end
		end
	elseif h.role == "shieldbearer" then
		local spell = r.taunt and SC.spell(r.taunt)
		if spell and now - (st.taunt or 0) >= math.max(spell.cd or 4, 1) then
			local radius = 3 -- the hired shieldbearer keeps its 3-tile reach (the players' Challenge is Tibia's 3x3)
			local pulled = 0
			for _, c in ipairs(SpireSpells.around(m:getPosition(), radius) or {}) do
				local tg = c:isMonster() and SC.mayFight(c) and c:getTarget()
				if tg and (tg == player or SC.body[tg:getId()]) and tg ~= m then
					-- the same challenge as the players' Challenge (exeta res): it walks to the shieldbearer and stays on it for the hold
					if not (SpireSpells.challenge and SpireSpells.challenge(c, m, spell.hold)) then
						c:addTarget(m, true)
						c:selectTarget(m)
					end
					pulled = pulled + 1
				end
			end
			if pulled > 0 then
				m:getPosition():sendMagicEffect(spell.effect or CONST_ME_SOUND_RED)
				st.taunt = now
			end
		end
	end
	-- a target that kept its distance for LEASH beats in a row is let go: the companion stays by its hirer and hits
	-- what comes to it (the lead, 2026-12-22: strikers chased bandits that keep their distance for half a hunt)
	if target and h.role ~= "mender" then
		if st.chaseId ~= target:getId() then
			st.chaseId, st.chase = target:getId(), 0
		end
		if near(m, target, 1) then
			st.chase = 0
		else
			st.chase = st.chase + 1
		end
		if st.chase > SC.LEASH then
			target = nil
			st.leashed = (st.leashed or 0) + 1
			pcall(function() m:setTarget(nil) end)
			pcall(function() m:setFollowCreature(player) end)
		end
	end
	if not target and h.role ~= "mender" then -- hit what comes: a monster beside it that is after its hirer or a companion
		for _, c in ipairs(SpireSpells.around(m:getPosition(), 1) or {}) do
			local tg = c:isMonster() and SC.mayFight(c) and c:getTarget()
			if tg and (tg == player or SC.body[tg:getId()]) then
				target = c
				break
			end
		end
	end
	if target then
		if m:getTarget() ~= target and (st.chase or 0) <= SC.LEASH then
			pcall(function() m:selectTarget(target) end)
		end
		local p = m:getPosition()
		if not near(m, target, 1) and st.lastPos and st.lastPos.x == p.x and st.lastPos.y == p.y and st.lastPos.z == p.z then
			st.stuck = (st.stuck or 0) + 1 -- a beat with a target out of reach and no step taken
		end
		st.lastPos = { x = p.x, y = p.y, z = p.z }
		if near(m, target, 1) then
			local s = SC.stats(player:getLevel(), h.role)
			local tid = target:getId()
			-- dealt as the hirer's own hit: the kill's experience is the hirer's (then the share is taken off)
			doTargetCombatHealth(player, target, COMBAT_PHYSICALDAMAGE, -s.lo, -s.hi, CONST_ME_HITAREA, ORIGIN_NONE)
			st.hits = (st.hits or 0) + 1
			local after = Creature(tid)
			if not after or after:getHealth() <= 0 then
				m:say(line("kill", player), TALKTYPE_MONSTER_SAY)
			end
		end
	end
end

-- a spell row by name, read from the spell table (never a copy of its numbers)
function SC.spell(name)
	for _, s in ipairs(SpireSpells and SpireSpells.list or {}) do
		if s.name == name then
			return s
		end
	end
end

-- Pure: a heal as the spell table's formula gives it for a Mystic of that level, then STRENGTH of it.
-- Spell rows: level/5 + magic*min + base .. level/5 + magic*max + base*2 (lib/spirebound/spells.lua header)
function SC.healAmount(level, spell)
	local ml = math.floor(level * D().MAGIC_PER_LEVEL)
	local lo = level / 5 + ml * (spell.min or 1) + (spell.base or 0)
	local hi = level / 5 + ml * (spell.max or 1) + (spell.base or 0) * 2
	return math.max(1, math.floor(D().STRENGTH * (lo + hi) / 2))
end

-- ---------------------------------------------------------------- events
SpireHooks.xp("companions", function(player, target, exp)
	local n = SC.partyOut(player)
	if n <= 0 then
		return exp
	end
	-- exploit review 2026-12-23: only real players who hunt beside the hirer count (near, and sharing by the party
	-- fair-share rule, progress.lua); a character left standing in town in the party no longer raised the hirer's share
	local real, now, me = 0, os.time(), player:getPosition()
	local party = player:getParty()
	local highest = player:getLevel()
	local members = party and party:getMembers() or {}
	if party then
		table.insert(members, party:getLeader())
		for _, m in ipairs(members) do
			highest = math.max(highest, m:getLevel())
		end
	end
	local seen = {}
	for _, m in ipairs(members) do
		local mp = m:getPosition()
		if m ~= player and not seen[m:getId()] and mp.z == me.z and mp:getDistance(me) <= 15
			and SpireProgress.wouldShare(m:getLevel(), highest, SpireProgress.activeAt[m:getId()], now) then
			real = real + 1
		end
		seen[m:getId()] = true
	end
	return exp * SC.expFactor(real + 1, n)
end)

local hurt = CreatureEvent("SpireCompanionHurt")
function hurt.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	if primaryType == COMBAT_HEALING then
		return primaryDamage, primaryType, secondaryDamage, secondaryType
	end
	local who = attacker and (attacker:getPlayer() or (attacker:getMaster() and attacker:getMaster():getPlayer()))
	if who then -- never in PvP: players (and their summons) can't hurt a companion
		return 0, primaryType, 0, secondaryType
	end
	local b = SC.body[creature:getId()]
	local guard = b and D().roles[b.role].guard
	if guard then
		primaryDamage = math.floor(primaryDamage * (1 - guard))
		secondaryDamage = math.floor(secondaryDamage * (1 - guard))
	end
	local left = creature:getHealth() - math.abs(primaryDamage) - math.abs(secondaryDamage)
	if left < creature:getMaxHealth() * 0.3 and creature:getHealth() >= creature:getMaxHealth() * 0.3 then
		creature:say(line("hurt", creature:getMaster()), TALKTYPE_MONSTER_SAY)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
hurt:register()

local fell = CreatureEvent("SpireCompanionDeath")
function fell.onDeath(creature)
	local b = SC.body[creature:getId()]
	SC.body[creature:getId()] = nil
	local p = b and Player(creature:getMaster() and creature:getMaster():getId() or 0)
	if p then
		local now = os.time()
		for _, h in ipairs(load(p)) do
			if h.cid == creature:getId() then
				h.cid = nil
				local wait = SC.fallWait(h, now)
				h.downUntil = now + wait
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format(
					"Your hired companion has fallen. It will be back beside you in %s, with the rest of its hour.", SpireWords.count(math.floor(wait / 60), "minute", "minutes")))
			end
		end
		save(p)
	end
	return true
end
fell:register()

local playerDeath = CreatureEvent("SpireCompanionHirerDeath")
function playerDeath.onDeath(player)
	if #load(player) > 0 then
		SC.dismissAll(player, false)
	end
	return true
end
playerDeath:register()

local login = CreatureEvent("SpireCompanionLogin")
function login.onLogin(player)
	player:registerEvent("SpireCompanionHirerDeath")
	player:registerEvent("SpireCompanionLogout")
	SC.hires[player:getGuid()] = nil
	if #load(player) > 0 then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your hired companions are still yours: they join you outside town.")
	end
	return true
end
login:register()

local logout = CreatureEvent("SpireCompanionLogout")
function logout.onLogout(player)
	for _, h in ipairs(load(player)) do
		despawn(h, false, player)
	end
	save(player)
	SC.hires[player:getGuid()] = nil
	return true
end
logout:register()

SC.lastBeat = SC.lastBeat or os.time()
local tick = GlobalEvent("SpireCompanionTick")
function tick.onThink(interval)
	local now = os.time()
	local seconds = math.max(1, now - SC.lastBeat)
	SC.lastBeat = now
	for _, p in ipairs(Game.getPlayers()) do
		local list = SC.hires[p:getGuid()]
		if list and #list > 0 then
			local ok, err = pcall(SC.beat, p, seconds, now)
			if not ok then
				logger.error("[Spirebound] companions for {}: {}", p:getName(), tostring(err))
			end
		end
	end
	return true
end
tick:interval(2000)
tick:register()

local dismiss = TalkAction("!dismiss")
function dismiss.onSay(player, words, param)
	if #load(player) == 0 then
		player:sendCancelMessage("You have no hired companions.")
		return true
	end
	SC.dismissAll(player, true)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Your companions have gone. Their hire is over.")
	return true
end
dismiss:separator(" ")
dismiss:groupType("normal")
dismiss:register()

-- The Company Board's "Hire" window
function SC.openWindow(player)
	local inParty, real = SC.partyCount(player)
	local text = string.format("A companion fights beside you for an hour of your time with it: %d gold at your level. "
		.. "Up to %d for a party of one or two. Each takes a share of the experience, so a real party earns more. "
		.. "Never in town, boss halls or player fights; idle while your cavebot runs. Your party has %d.",
		SC.price(player:getLevel()), D().MAX_PER_PARTY, inParty)
	local w = ModalWindow(SC.WINDOW, "Hire a companion", text)
	for i, role in ipairs(D().ORDER) do
		local r = D().roles[role]
		w:addChoice(i, r.name .. ": " .. r.about)
	end
	w:addButton(1, "Hire")
	w:addButton(2, "Close")
	w:setDefaultEnterButton(1)
	w:setDefaultEscapeButton(2)
	w:sendToPlayer(player)
	player:registerEvent("SpireCompanionWindow")
end

local window = CreatureEvent("SpireCompanionWindow")
function window.onModalWindow(player, windowId, buttonId, choiceId)
	if windowId ~= SC.WINDOW then
		return true
	end
	player:unregisterEvent("SpireCompanionWindow")
	local role = D().ORDER[choiceId]
	if buttonId == 1 and role then
		local _, msg = SC.hire(player, role)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, msg)
	end
	return true
end
window:register()

