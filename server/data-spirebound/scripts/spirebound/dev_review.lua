-- Real-character checks for the Floor 1 review fixes (tools/loadtest.py review). Like dev_loadbot.lua: only when the
-- server was started with SPIRE_LOADTEST=1 (tools/loadtest.py does that on its own test copy; the live server never
-- sets it), and only for the loadbotN@localhost test accounts. Each command does one thing to a real, logged-in
-- character through the game's own code and logs the result as a "[LOADTEST] rv ..." line the tool reads.
--   /rv mode <normal|hardcore|deathgame>   choose a difficulty (as the Registrar does), then the login blessing rule
--   /rv state                              log level, experience, blessings, difficulty
--   /rv die                                a real monster appears next to you and kills you (a real death)
--   /rv weapon <gear id> <tier> <0/1>      that Spirebound weapon in your hand, full familiarity, awakened or not
--   /rv hit [monster]                      one real hit of exactly 100 on a real monster; logs what it lost
--   /rv xp <monster>                       kill one; logs the experience that arrived
--   /rv bot on|off                         the cavebot switch
--   /rv loot <monster> <n>                 kill n; logs the coins that reached you (bank and bag)
--   /rv dg <case> <other player>           review A8-2: a Death Game death next to another real player; logs the verdict
--                                          (cases: dragfought, dragged, firstvictim, firstother)
--   /rv axelord                            review A4-6: kill the real Axe-Lord; logs what reached your bank
--   /rv shrine                             review item 10: step on the Sealed Shrine secret, then again as if another
--                                          character of the same account found it; logs the gold each time
--   /rv dailyfresh | dailyalt              item 10: forget the account's (fresh) or only this character's (alt) daily
--   /rv boxprep [fresh]                    item 10: stand by the Underkeep strongbox ("fresh": forget the account's day)
--   /rv fishprep | fishstate               review A7-1: a rod in the left hand and worms on the river bank at
--                                          1122,1213 (water at 1125,1213); fishstate logs the fishing tries so far
--   /rv levelnine                          review A9: a real level-up from 8 to 9; logs whether the "slower" hint came
--   /rv journal                            review A5-1: the Journal's Quests tab as the client receives it
--   /rv shopon | newseason | shopstate     review S-1: open the shop with 1,000 coins (fresh ledger); then forget this
--                                          season's hand-over and the items (as a wipe does) and log out; then count the
--                                          candelabra in the Store Inbox
--   /rv perkhit                            tester: a 100 hit on a monster at 20% health, without and then with the
--                                          Executioner perk; logs both (MonsterType:isBoss crashed every hit)
--   /rv pvpdmg <other player>              tester: the other player hits you; logs the PvP damage the credit rules saw
--   /rv privprep [key]                     tester: by the private hall's door with Floor 2 open, with or without the key
--   /rv argoto | arwield | arstate         AR1: in front of Garrick, facing him, with 1,000 gold; the plain sword just bought from Garrick into the weapon hand with 3
--                                          rough Hearth Shards; then log what is in the hand (tier, quality, attack, power)
--   /rv where                              log your position
--   /rv econprep | econstate               HL8: Floor 2 open, beside Outfitter Rhosyn of Highrest with 3 grazer horns, 4
--                                          strider plumes, 1 slinger's woven cord and 1,000 gold (no other money); then
--                                          log the gold and those items, strong health potions and onyx arrows
--   /rv tourroom | tourstate               the town tour (2026-12-28): arrive in Doorwarden Elka's room as after Bramblejaw;
--                                          then log the quest's state, who was met, the task held, in the room or not
--   /rv goto <npc>                         stand beside that NPC (and get 1,000 gold)
--   /rv crystalfloor <mode> x y z          TC1: stand at x,y,z with the Amber Waycrystal on the tile west of you (so a
--                                          test can right-click it); mode "fight": a wolf bites you first
--   /rv chestprep <ground> [alt]           tester: stand by that ground's chest; "alt": forget this character's own record
--                                          (as a second character of the same account), keep the account's
--   /rv wellvein                           tester: the Well Vein secret for this character, then as a second one
--   /rv taskdone                           tester: a finished Field Rat task, a full backpack, then report it
--   /rv bossreload                         review A4-5: fight the real Gate Hound, lose its fight record (as a script
--                                          reload does), kill it; logs whether you were still credited
--   /rv hlprep | hlstate                   HL5: Floor 2 open and 1,000 gold; then log every Herd Road chapter (state:step),
--                                          Highrest's errands, titles, the Floor 2 perk, Verdant Waycrystals and gold
--   /rv hlspot <object>                    HL5: stand beside that Herd Road object; the "use" line for it goes into
--                                          hl_<name>.txt (loadbot "usefile")
--   /rv hlcarry <item> <object>            HL5: beside the object, with the story item (coil, bell) on your own tile; the
--                                          "use with" line goes into hl_<name>.txt (loadbot "usewithfile")
--   /rv hlgoto <npc>                       HL5: stand within talking distance of that NPC (no gold)
--   /rv hlcount <ids>                      HL5: how many of each item you carry, and your bank balance
--   /rv hlskip <n>                         HL5: chapters 1 to n-1 of the Herd Road done, chapter n taken (one chapter alone)
--   /rv hlkill                             HL5: hit every monster the burnt pack let out, next to you, as you
--   /rv hlboss <name>                      HL5: beside the real Horn Brute or Crowned Aurochs; one killing hit as you
--   (and every answer a Highrest person gives a test character is logged as "rv hltalk")
--   /rv npcnear <dir> <name>               night run 2026-12-23: on the nearest free tile beside that NPC (or across its
--                                          counter), facing n/e/s/w ("away": straight away from it); logs the spot
--   /rv npcat <x> <y> <z> <dir>            on that tile facing n/e/s/w (the tester's own spot beside Taskmaster Rhen)
--   (and every bank balance an NPC tells a test character is logged as "rv npcbalance")
if os.getenv("SPIRE_LOADTEST") ~= "1" then
	return
end

local function isBot(player)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	return email and email:match("^loadbot%d*@localhost$") ~= nil
end

-- all test characters log in from 127.0.0.1, which would make every one of them a "friend" (same IP) for the Death Game
-- rules; on test servers the loadbot characters count as coming from different places
local realInfo = Difficulty.playerInfo
function Difficulty.playerInfo(p)
	local info = realInfo(p)
	if isBot(p) then
		info.ip = 0
	end
	return info
end

local function blessings(player)
	local n = 0
	for b = 1, 8 do
		if player:hasBlessing(b) then
			n = n + 1
		end
	end
	return n
end

local function state(player, what)
	logger.info("[LOADTEST] rv {} {} level={} exp={} bless={} mode={} hp={} gold={}", what, player:getName(), player:getLevel(),
		player:getExperience(), blessings(player), Difficulty.get(player), player:getHealth(), player:getBankBalance() + player:getMoney())
end

local function accountDaily(player)
	return kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-daily")
end

local MODES = { normal = Difficulty.NORMAL, hardcore = Difficulty.HARDCORE, deathgame = Difficulty.DEATHGAME }

local sp2 = {} -- SP2: playerId -> the rats laid out for a spell test
local rv = TalkAction("/rv")
function rv.onSay(player, words, param)
	if not isBot(player) then
		return false
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	if cmd == "mode" and MODES[rest] then
		player:kv():scoped("spirebound"):remove("difficulty")
		Difficulty.set(player, MODES[rest]) -- what the Registrar calls
		SpireDifficulty.youngBlessings(player) -- the login rule, for the new mode
		state(player, "mode")
	elseif cmd == "state" then
		state(player, "state")
	elseif cmd == "spread" then -- CR5 crowd: "/rv spread <ground> <n>": the n-th free open tile of that ground, so a crowd
		-- logging in at one start doesn't land in the temple (the engine's place for a login whose tile is taken)
		local gid, n = rest:match("^(%S+)%s+(%d+)$")
		local g
		for _, x in ipairs(SpireWilds.grounds) do
			if x.id == gid then
				g = x
			end
		end
		local found, k = nil, 0
		if g then
			local want = tonumber(n) or 0
			for y = g.y1 + 4, g.y2 - 4, 2 do
				for x = g.x1 + 4, g.x2 - 4, 2 do
					local t = not found and Tile(Position(x, y, g.z))
					if t and t:getGround() and not t:hasFlag(TILESTATE_PROTECTIONZONE) and not t:getHouse()
							and t:isWalkable(false, false, false, false, true) and not t:getTopCreature() then
						if k == want then
							found = t:getPosition()
						end
						k = k + 1
					end
				end
			end
		end
		if found then
			player:teleportTo(found, true)
		end
		local now = Tile(player:getPosition())
		logger.info("[LOADTEST] rv spread {} found={} pz={}", player:getName(), found and 1 or 0, (now and now:hasFlag(TILESTATE_PROTECTIONZONE)) and 1 or 0)
	elseif cmd == "die" then
		-- a crowd lands some bots on safe tiles round a crowded start: die out in the open, as a hunter would
		local here = player:getPosition()
		local t0 = Tile(here)
		local seen, open, tried = 0, 0, 0
		if t0 and t0:hasFlag(TILESTATE_PROTECTIONZONE) then
			local moved = false
			for r = 1, 20 do
				for dx = -r, r do
					for dy = -r, r do
						if not moved and (math.abs(dx) == r or math.abs(dy) == r) then
							local t = Tile(Position(here.x + dx, here.y + dy, here.z))
							seen = seen + 1
							if t and t:getGround() and not t:hasFlag(TILESTATE_PROTECTIONZONE) and not t:getHouse() then
								open = open + 1
								if t:isWalkable(false, false, false, false, true) and not t:getTopCreature() then
									tried = tried + 1
									player:teleportTo(t:getPosition(), true)
									local now = Tile(player:getPosition())
									moved = now and not now:hasFlag(TILESTATE_PROTECTIONZONE)
								end
							end
						end
					end
				end
				if moved then
					break
				end
			end
		end
		state(player, "before_death")
		local m = Game.createMonster(rest ~= "" and rest or "Meadow Wolf", player:getPosition(), true, true)
		if m then
			local hit = player:getMaxHealth() * 3
			doTargetCombatHealth(m, player, COMBAT_PHYSICALDAMAGE, -hit, -hit, CONST_ME_NONE)
		end
		local tile = Tile(player:getPosition())
		logger.info("[LOADTEST] rv die {} monster={} seen={} open={} tried={} pz={} dead={}", player:getName(), m and "yes" or "no", seen, open, tried,
			(tile and tile:hasFlag(TILESTATE_PROTECTIONZONE)) and 1 or 0, player:isRemoved() and 1 or ((player:getHealth() <= 0) and 1 or 0))
	elseif cmd == "weapon" then -- "/rv weapon <gear id> <tier> <awakened 0/1>": in the hand, at full familiarity
		local id, tier, awake = rest:match("^(%S+)%s+(%d+)%s+(%d)")
		local item = id and SpireGear.equip(player, id)
		if item then
			local T = SpireGearData.FAMILIARITY_POINTS[SpireGear.def(id).floor]
			SpireGear.setState(item, { tier = tonumber(tier), famPoints = T[#T], awakened = awake == "1" })
		end
		local held = SpireGear.mainWeapon(player)
		logger.info("[LOADTEST] rv weapon {} held={} power={}", player:getName(), held and (held:getName():gsub(" ", "_")) or "none",
			math.floor(SpireGear.power(held and SpireGear.state(held)) * 100 + 0.5))
	elseif cmd == "hit" then -- one real hit of exactly 100 on a real monster: what does the monster lose?
		local m = Game.createMonster(rest ~= "" and rest or "Ruin Sentinel", player:getPosition(), true, true)
		if m then
			local before = m:getHealth()
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -100, -100, CONST_ME_NONE, ORIGIN_MELEE)
			logger.info("[LOADTEST] rv hit {} dealt={}", player:getName(), before - m:getHealth())
			m:remove()
		end
	elseif cmd == "xp" then -- kill one real monster: how much experience arrives?
		local before = player:getExperience()
		local m = Game.createMonster(rest, player:getPosition(), true, true)
		if m then
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
		end
		addEvent(function(pid)
			local p = Player(pid)
			if p then
				logger.info("[LOADTEST] rv xp {} gained={} mode={} botting={}", p:getName(), p:getExperience() - before, Difficulty.get(p), SpireCavebot.botting(p) and 1 or 0)
			end
		end, 500, player:getId())
	elseif cmd == "skill" then -- 1000 raw sword-training tries through the engine: how many arrive?
		local before = player:getSkillTries(SKILL_SWORD)
		local lvl = player:getSkillLevel(SKILL_SWORD)
		player:addSkillTries(SKILL_SWORD, 1000)
		local got = player:getSkillTries(SKILL_SWORD) - before
		local voc = player:getVocation()
		for l = lvl + 1, player:getSkillLevel(SKILL_SWORD) do
			got = got + voc:getRequiredSkillTries(SKILL_SWORD, l)
		end
		logger.info("[LOADTEST] rv skill {} level={} tries={}", player:getName(), player:getLevel(), got)
	elseif cmd == "bot" then -- the cavebot switch, as the client reports it
		SpireCavebot.setState(player:getGuid(), rest == "on", os.time())
		logger.info("[LOADTEST] rv bot {} botting={}", player:getName(), SpireCavebot.botting(player) and 1 or 0)
	elseif cmd == "dg" then -- "/rv dg <case> <other player>": a real Death Game death beside a real other player
		local case, otherName = rest:match("^(%a+)%s+(.+)$")
		local o = otherName and Player(otherName)
		if not o then
			logger.info("[LOADTEST] rv dg {} case={} verdict=no_partner", player:getName(), tostring(case))
			return true
		end
		player:kv():scoped("spirebound"):remove("difficulty")
		Difficulty.set(player, Difficulty.DEATHGAME)
		local spot = Position(1250, 1055, 7)              -- open meadow east of the labyrinth corridor (open PvP)
		if case == "bossother" then                        -- the private boss hall (a boss room: PvP for all, no skull)
			local h = WorldPoints.boss_private_floor1
			spot = Position(h.x, h.y + 4, h.z)
		end
		player:teleportTo(spot, true)
		o:teleportTo(Position(spot.x + 1, spot.y, spot.z), true)
		local m = Game.createMonster("Meadow Wolf", Position(spot.x, spot.y + 1, spot.z), true, true)
		local guid, name, maxhp = player:getGuid(), player:getName(), player:getMaxHealth()
		local otherHp = o:getHealth()
		local myHp = player:getHealth()
		if case == "dragged" or case == "dragfought" then
			doTargetCombatHealth(m, o, COMBAT_ENERGYDAMAGE, -40, -40, CONST_ME_NONE)      -- the wolf bit the other player
		end
		if case == "dragfought" then
			doTargetCombatHealth(player, m, COMBAT_ENERGYDAMAGE, -5, -5, CONST_ME_NONE)    -- and the victim fought it too
		end
		if case == "firstvictim" then
			doTargetCombatHealth(player, o, COMBAT_ENERGYDAMAGE, -5, -5, CONST_ME_NONE)    -- the victim struck first
		end
		if case == "firstvictim" or case == "firstother" or case == "bossother" then
			local big = math.floor(maxhp * 0.4)   -- PvP damage arrives halved: about 20% lands
			doTargetCombatHealth(o, player, COMBAT_ENERGYDAMAGE, -big, -big, CONST_ME_NONE)
		end
		local pvpLoss = myHp - player:getHealth()
		for _, h in ipairs(SpireDeathGame.hits[guid] or {}) do
			logger.info("[LOADTEST] rv dghit {} amount={} outside={} aggressor={} maxhp={}", name, h.amount, tostring(h.outside), tostring(h.aggressor), maxhp)
		end
		local otherLoss = otherHp - o:getHealth()
		doTargetCombatHealth(m, player, COMBAT_PHYSICALDAMAGE, -maxhp * 3, -maxhp * 3, CONST_ME_NONE)   -- the wolf kills
		addEvent(function()
			local retired = kv.scoped("player"):scoped(tostring(guid)):scoped("spirebound"):get("retired") == true
			logger.info("[LOADTEST] rv dg {} case={} verdict={} pvp_loss={} other_loss={} zone={}", name, case,
				retired and "retire" or "saved", pvpLoss, otherLoss, SpirePvP.zoneAt(spot))
		end, 1000)
	elseif cmd == "axelord" then
		local spot = WorldPoints.axe_lord_spawn
		local boss
		for _, c in ipairs(Game.getSpectators(spot, false, false, 14, 14, 14, 14)) do
			if c:getName() == "Axe-Lord of the Stair" then
				boss = c
			end
		end
		boss = boss or SpireBoss.spawn("Axe-Lord of the Stair")
		local bank = player:getBankBalance() + player:getMoney() -- the hoard's share lands in the backpack since QA4
		player:teleportTo(Position(spot.x, spot.y + 2, spot.z), true)
		local hp = boss:getMaxHealth() * 3
		doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -hp, -hp, CONST_ME_NONE, ORIGIN_MELEE)
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p then
				logger.info("[LOADTEST] rv axelord {} bank_gain={}", p:getName(), p:getBankBalance() + p:getMoney() - bank)
			end
		end, 1000)
	elseif cmd == "shrine" then
		local pos = WorldPoints.secret_s7
		kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-secretgold"):remove("sealed_shrine")
		local secrets = player:kv():scoped("spirebound-secrets")
		local function stepOn()
			secrets:remove("s7")                                   -- this character has not found it (yet)
			player:teleportTo(Position(pos.x, pos.y + 2, pos.z), true)
			local before = player:getBankBalance() + player:getMoney()
			player:teleportTo(pos)                                 -- a real step onto the secret tile
			return player:getBankBalance() + player:getMoney() - before
		end
		local first = stepOn()
		local second = stepOn()
		for _, c in ipairs(Game.getSpectators(pos, false, false, 4, 4, 4, 4)) do
			if c:isMonster() then
				c:remove()                                         -- the guardians it woke
			end
		end
		logger.info("[LOADTEST] rv shrine {} first={} second={}", player:getName(), first, second)
	elseif cmd == "dailyfresh" or cmd == "dailyalt" then
		player:kv():scoped("spirebound"):remove("daily_last")
		player:kv():scoped("spirebound"):remove("daily_streak")
		if cmd == "dailyfresh" then
			accountDaily(player):remove("daily_last")
			accountDaily(player):remove("daily_streak")
		end
		state(player, cmd)
		local pid = player:getId()
		addEvent(function()                      -- a real logout, so the next login runs the login events again
			local p = Player(pid)
			if p then
				p:remove()
			end
		end, 500)
	elseif cmd == "tonightprep" then                -- N5: a fresh day for the daily reward and the Path's login goal, then log out
		accountDaily(player):remove("daily_last")
		accountDaily(player):remove("daily_streak")
		local st = SpirePath.state(player)
		local had = st.points or 0
		if st.buckets then
			st.buckets.d_login = nil
		end
		player:kv():scoped("spirebound-path"):set("state", st)
		logger.info("[LOADTEST] rv tonightprep {} points={} gold={}", player:getName(), had, player:getMoney() + player:getBankBalance())
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p then
				p:remove()
			end
		end, 500)
	elseif cmd == "tonight" then                    -- N5: what this login paid, and the Tonight page as the Journal builds it
		local now = os.time()
		local st = SpirePath.state(player)
		local b = (st.buckets or {}).d_login
		local today = math.floor(now / 86400)
		local d = accountDaily(player)
		local r = SpireJournal.build(player, "tonight")
		local text = r and table.concat(r.lines, "\n") or ""
		local function has(s)
			return text:find(s, 1, true) and 1 or 0
		end
		logger.info("[LOADTEST] rv tonight {} pathlogin={} points={} streak={} paidtoday={} gold={} season={} daily={} beacon={} chronicle={} extras={} lines={}",
			player:getName(), (b and b.done and b.p == SpirePath.periodOf("day", now)) and 1 or 0, st.points or 0,
			d:get("daily_streak") or 0, d:get("daily_last") == today and 1 or 0, player:getMoney() + player:getBankBalance(),
			has("Season Path"), has("Daily reward: collected today"), has("Floor 1 Beacon"), has("Spire Chronicle"),
			has("lucky climber"), r and #r.lines or 0)
	elseif cmd == "extras" then                -- N5: force the weekend extras on or off for a test ("clear" goes back to the calendar)
		SpireDaily.extrasForced = (rest == "on") and true or ((rest == "off") and false or nil)
		logger.info("[LOADTEST] rv extras {} on={}", player:getName(), SpireDaily.extrasToday() and 1 or 0)
	elseif cmd == "quizask" then               -- N5: the quiz's own timer step, then close it again
		SpireQuiz.open = nil
		SpireQuiz.ask()
		logger.info("[LOADTEST] rv quizask {} asked={}", player:getName(), SpireQuiz.open and 1 or 0)
		SpireQuiz.open = nil
	elseif cmd == "boxprep" then
		if rest == "fresh" then
			accountDaily(player):remove("underkeep_box1")
		end
		player:kv():scoped("spirebound-underkeep"):remove("box1")
		local c = WorldPoints.underkeep_chest
		player:teleportTo(Position(c.x - 1, c.y, c.z), true)
		local tile, ids = Tile(c), {}
		for i, it in ipairs(tile and tile:getItems() or {}) do
			table.insert(ids, it:getId() .. "@" .. tostring(tile:getThingIndex(it)))
		end
		logger.info("[LOADTEST] rv boxtile {} at={},{},{} items={}", player:getName(), player:getPosition().x, player:getPosition().y,
			player:getPosition().z, table.concat(ids, ","))
		state(player, "boxprep")
	elseif cmd == "fishprep" then
		player:addItem(SpireFishing.WORM, 50)
		player:teleportTo(Position(1122, 1213, 7), true)
		local spot = Position(1121, 1213, 7)                     -- the rod lies beside you (a rod can't be held in a hand)
		for _, it in ipairs(Tile(spot) and Tile(spot):getItems() or {}) do
			it:remove()
		end
		local rod = Game.createItem(3483, 1, spot)
		local t = Tile(Position(1125, 1213, 7))
		logger.info("[LOADTEST] rv fishprep {} water={} rod={} stack={}", player:getName(), t and t:getGround() and t:getGround():getId() or 0,
			rod and rod:getId() or 0, rod and Tile(spot):getThingIndex(rod) or -1)
		logger.info("[LOADTEST] rv fishstate {} tries={}", player:getName(), player:getSkillTries(SKILL_FISHING))
	elseif cmd == "fishstate" then
		logger.info("[LOADTEST] rv fishstate {} tries={}", player:getName(), player:getSkillTries(SKILL_FISHING))
	elseif cmd == "levelnine" then
		if player:getLevel() > 8 then -- back down to level 8 (a level-8 test character may not use chat commands)
			player:removeExperience(player:getExperience() - Game.getExperienceForLevel(8), false)
		end
		local got = {}
		local real = Player.sendTextMessage
		Player.sendTextMessage = function(self, t, text, ...)
			if self:getId() == player:getId() then
				table.insert(got, tostring(text))
			end
			return real(self, t, text, ...)
		end
		local ok, err = pcall(function()
			player:addExperience(Game.getExperienceForLevel(9) - player:getExperience() + 1, false)
		end)
		Player.sendTextMessage = real
		local hint = false
		for _, t in ipairs(got) do
			hint = hint or t:find("experience comes slower", 1, true) ~= nil
		end
		logger.info("[LOADTEST] rv level9 {} level={} hint={} ok={}", player:getName(), player:getLevel(), hint and 1 or 0, ok and 1 or tostring(err))
	elseif cmd == "journal" then
		local _, lines = SpireJournal.quests(player)
		local group = 0
		for _, l in ipairs(lines) do
			if l:find("Gate Hound", 1, true) and l:find("Stonehorn Ram", 1, true) then
				group = group + 1
			end
		end
		logger.info("[LOADTEST] rv journal {} lines={} stairkey_group_line={}", player:getName(), #lines, group)
	elseif cmd == "shopon" then
		SpireShop.ENABLED = true                                  -- test servers only (closed until launch)
		local s = kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-shop")
		s:remove("bought")
		s:remove("deliveredSeason")
		SpireShop.setCoins(player, 1000)
		logger.info("[LOADTEST] rv shopon {} coins={}", player:getName(), SpireShop.coinsOf(player))
	elseif cmd == "newseason" then
		local s = kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-shop")
		s:set("deliveredSeason", SpireSeason.current() - 1)      -- as if it was bought last season
		local had = player:getItemCount(2911)
		player:removeItem(2911, had)                              -- the wipe took the character and its items
		logger.info("[LOADTEST] rv newseason {} had={} bought={}", player:getName(), had, tostring((s:get("bought") or {}).candelabrum))
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p then
				p:remove()
			end
		end, 500)
	elseif cmd == "shopstate" then
		local inbox = player:getStoreInbox()
		logger.info("[LOADTEST] rv shopstate {} inbox={} carried={}", player:getName(), inbox and inbox:getItemCountById(2911) or -1,
			player:getItemCount(2911))
	elseif cmd == "perkhit" then
		local function hit()
			local m = Game.createMonster("Stonehorn Ram", player:getPosition(), true, true)   -- 900 health: 20% still takes a full hit
			m:addHealth(-math.floor(m:getMaxHealth() * 0.8))
			local before = m:getHealth()
			logger.info("[LOADTEST] rv perkmon {} hp={} max={}", player:getName(), m:getHealth(), m:getMaxHealth())
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -100, -100, CONST_ME_NONE, ORIGIN_MELEE)
			local d = before - m:getHealth()
			m:remove()
			return d
		end
		player:kv():scoped("spirebound-perks"):remove("floor1")
		SpirePerks.apply(player)
		local plain = hit()
		SpirePerks.choose(player, 1, "executioner")
		local perk = hit()
		local fx = SpirePerks.effects(player)
		logger.info("[LOADTEST] rv perkhit {} plain={} executioner={} effects={} pure={}", player:getName(), plain, perk, #fx,
			SpirePerks.dealt(fx, 100, 0.2, false, function() return 1 end))
	elseif cmd == "pvpdmg" then
		local o = Player(rest)
		if not o then
			logger.info("[LOADTEST] rv pvpdmg {} seen=-1", player:getName())
			return true
		end
		local spot = Position(1250, 1055, 7)
		player:teleportTo(spot, true)
		o:teleportTo(Position(spot.x + 1, spot.y, spot.z), true)
		local hp = player:getHealth()
		doTargetCombatHealth(o, player, COMBAT_ENERGYDAMAGE, -100, -100, CONST_ME_NONE)
		logger.info("[LOADTEST] rv pvpdmg {} lost={} seen={}", player:getName(), hp - player:getHealth(),
			SpirePvP.damageFrom(player:getGuid(), o:getGuid(), os.time(), 60))
	elseif cmd == "privprep" then
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0)        -- Floor 2 open on this test copy
		end
		local k = player:kv():scoped("spirebound")
		if rest == "key" then
			k:set("stair_key_pilot", 1)
		else
			k:remove("stair_key_pilot")
		end
		player:kv():scoped("spirebound-bosslock"):remove("1")
		SpireBoss.privateBusy[1] = nil
		local d = WorldPoints.lab3_up
		player:teleportTo(Position(d.x + 1, d.y, d.z), true)
		logger.info("[LOADTEST] rv privprep {} key={} floor2={}", player:getName(), SpireStairKey.has(player) and 1 or 0, Floors.isOpen(2) and 1 or 0)
	elseif cmd == "floorsreset" then                       -- undo privprep's Floor 1 clear (the test database is shared)
		for n = 1, 10 do
			Floors.reset(n)
		end
		if SpireScope and SpireScope.realFloorSealed then
			SpireScope.floorSealed, SpireScope.realFloorSealed = SpireScope.realFloorSealed, nil
		end
		logger.info("[LOADTEST] rv floorsreset {} floor2={}", player:getName(), Floors.isOpen(2) and 1 or 0)
	elseif cmd == "econprep" or cmd == "econstate" then -- HL8: Floor 2's economy through the real Highrest NPCs
		if cmd == "econprep" then
			if not Floors.get(1).bossDeadAt then
				Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (floorsreset undoes it)
			end
			player:removeMoney(player:getMoney())
			player:setBankBalance(0)
			player:addMoney(1000)
			for _, it in ipairs({ { 12312, 3 }, { 11684, 4 }, { 11448, 1 } }) do
				player:addItem(it[1], it[2])
			end
			local n = Npc("Outfitter Rhosyn") -- (HL5: the Outfitter of Highrest has a name)
			if n then
				local p = n:getPosition()
				player:teleportTo(Game.getClosestFreeTile and Game.getClosestFreeTile(player, p) or Position(p.x, p.y + 1, p.z), true)
			end
		end
		local p = player:getPosition()
		logger.info("[LOADTEST] rv {} {} gold={} horn={} plume={} cord={} hppot={} onyx={} floortwo={} x={} y={} z={}", cmd, player:getName(),
			player:getMoney() + player:getBankBalance(), player:getItemCount(12312), player:getItemCount(11684), player:getItemCount(11448),
			player:getItemCount(236), player:getItemCount(7365), Floors.isOpen(2) and 1 or 0, p.x, p.y, p.z)
	elseif cmd == "argoto" then -- AR1: in front of Garrick, facing him (Armorer Hesta stands beside him and would take the "hi")
		local n = Npc("Weaponsmith Garrick")
		if n then
			local p = n:getPosition()
			player:teleportTo(Position(p.x, p.y + 1, p.z), true)
			player:setDirection(DIRECTION_NORTH)
		end
		player:setBankBalance(player:getBankBalance() + 1000)
		state(player, "goto")
	elseif cmd == "arwield" then -- AR1: the plain sword just bought goes into the weapon hand (as a drag does), and 3 rough shards
		local held = player:getSlotItem(CONST_SLOT_LEFT)
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		if held and bp then
			held:moveTo(bp)
		end
		local sword = nil
		for _, it in ipairs(SpireGear.carried(player)) do
			if it:getId() == 3264 and not it:getCustomAttribute("sb_gear") and not it:hasAttribute(ITEM_ATTRIBUTE_NAME) then
				sword = it
			end
		end
		local moved = false
		if sword then -- (the plain sword itself, re-placed into the weapon hand: it carries nothing to lose)
			local copy = sword:clone()
			sword:remove()
			moved = player:addItemEx(copy, false, CONST_SLOT_LEFT) == RETURNVALUE_NOERROR
		end
		player:addItem(SpireGearData.tokens[1].rough, 3)
		local inHand = player:getSlotItem(CONST_SLOT_LEFT)
		logger.info("[LOADTEST] rv arwield {} bought={} moved={} hand={} gold={}", player:getName(), sword and 1 or 0, moved and 1 or 0,
			inHand and inHand:getId() or 0, player:getMoney() + player:getBankBalance())
	elseif cmd == "arstate" then -- AR1: the piece in the weapon hand as the game sees it
		local it = player:getSlotItem(CONST_SLOT_LEFT)
		local s = it and SpireGear.state(it)
		logger.info("[LOADTEST] rv arstate {} item={} name={} gear={} tier={} quality={} attack={} power={} shards={} gold={}", player:getName(),
			it and it:getId() or 0, it and (it:getName():gsub(" ", "_")) or "none", it and tostring(it:getCustomAttribute("sb_gear")) or "none",
			s and s.tier or -1, s and tostring(s.quality) or "none",
			it and (it:getAttribute(ITEM_ATTRIBUTE_ATTACK) ~= 0 and it:getAttribute(ITEM_ATTRIBUTE_ATTACK) or ItemType(it:getId()):getAttack()) or 0,
			math.floor(SpireGear.power(s) * 1000 + 0.5), player:getItemCount(SpireGearData.tokens[1].rough), player:getMoney() + player:getBankBalance())
	elseif cmd == "arfind" then -- AR2: "<monster>|<item id>|<quality roll>": the monster dies next to the player (its
		-- real death, corpse and loot callbacks) and drops the ladder piece under test; hands emptied for the drag
		local mname, iid, roll = rest:match("^(.-)|(%d+)|([%d%.]+)$")
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
			local held = player:getSlotItem(slot)
			if held and bp then
				held:moveTo(bp)
			end
		end
		SpireGear.testDrop = SpireGear.testDrop or {}
		SpireGear.testDrop[player:getId()] = tonumber(iid)
		SpireGear.testItem = SpireGear.testItem or {}
		SpireGear.testItem[player:getId()] = tonumber(iid)
		SpireGear.forceLadder = SpireGear.forceLadder or {}
		SpireGear.forceLadder[player:getId()] = tonumber(roll)
		local p = player:getPosition()
		local m = Game.createMonster(mname or "", Position(p.x + 1, p.y, p.z), false, true)
		local mp = m and m:getPosition()
		if m then
			doTargetCombatHealth(player, m, COMBAT_PHYSICALDAMAGE, -1000000, -1000000, CONST_ME_NONE)
		end
		logger.info("[LOADTEST] rv arspot {} mx={} my={} px={} py={}", player:getName(), mp and mp.x or 0, mp and mp.y or 0, p.x, p.y)
		logger.info("[LOADTEST] rv arfind {} monster={} dead={}", player:getName(), m and 1 or 0, (m and not m:isRemoved() and m:getHealth() > 0) and 0 or 1)
	elseif cmd == "artake" then -- AR2: the piece out of the corpse beside the player onto the ground there (the drag picks it up)
		local p = player:getPosition()
		local found, seen = nil, {}
		for dx = -1, 1 do -- the corpse lies where the monster stood: beside the player
			for dy = -1, 1 do
				local tile = Tile(Position(p.x + dx, p.y + dy, p.z))
				for _, it in ipairs(tile and tile:getItems() or {}) do
					if it:isContainer() then
						table.insert(seen, it:getId() .. ":" .. it:getSize())
						for i = it:getSize() - 1, 0, -1 do
							local x = it:getItem(i)
							if x and SpireGear.byItem[x:getId()] then
								found = x
							end
						end
					end
				end
			end
		end
		local where = found and "corpse" or "none"
		if not found then -- the game's auto-loot puts a kill's loot straight into the killer's bags
			for _, it in ipairs(SpireGear.carried(player)) do
				if it:getId() == (SpireGear.testItem or {})[player:getId()] then
					found, where = it, "bag"
				end
			end
		end
		logger.info("[LOADTEST] rv arcorpses {} seen={} where={}", player:getName(), table.concat(seen, ","), where)
		local s = found and SpireGear.state(found)
		if found then
			found:moveTo(Position(p.x + 1, p.y, p.z))
		end
		local look = found and (found:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) ~= "" and found:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ItemType(found:getId()):getDescription()) or ""
		logger.info("[LOADTEST] rv artake {} item={} name={} quality={} look={}", player:getName(), found and found:getId() or 0,
			found and (found:getName():gsub(" ", "_")) or "none", s and tostring(s.quality) or "none", (look:gsub("%s", "_")))
	elseif cmd == "arladder" then -- AR3: the Upgrade tab exactly as !upgrade sends it to the client: its ladder lines
		local reply = SpireJournal.build(player, "upgrade")
		local n, sample = 0, {}
		for _, l in ipairs(reply.lines or {}) do
			if l:find("best for your level", 1, true) then
				n = n + 1
				if l:find("NEXT:", 1, true) then
					table.insert(sample, l)
				end
			end
		end
		logger.info("[LOADTEST] rv arladder {} level={} voc={} kinds={} nexts={}", player:getName(), player:getLevel(),
			player:getVocation():getBaseId(), n, (table.concat(sample, "|"):gsub("%s", "_")))
	elseif cmd == "argold" then -- AR2: the gold a character has (to read a shop's price)
		logger.info("[LOADTEST] rv argold {} gold={}", player:getName(), player:getMoney() + player:getBankBalance())
	elseif cmd == "arworn" then -- AR2: what the weapon hand holds, its look text and what it does
		local it = player:getSlotItem(CONST_SLOT_LEFT)
		local s = it and SpireGear.state(it)
		local look = it and (it:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) ~= "" and it:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ItemType(it:getId()):getDescription()) or ""
		logger.info("[LOADTEST] rv arworn {} item={} name={} quality={} power={} level={} look={}", player:getName(), it and it:getId() or 0,
			it and (it:getName():gsub(" ", "_")) or "none", s and tostring(s.quality) or "none", s and math.floor(SpireGear.power(s) * 1000 + 0.5) or 0,
			player:getLevel(), (look:gsub("%s", "_")))
	elseif cmd == "spset" then -- SP2 "/rv spset <layout> [hurt]": sturdy rats laid out for one spell shape, you facing east
		-- layouts: front (3 in front, 1 behind them), line (8 in a row east), ring (8 around you, 1 two steps off),
		-- cluster (a target 3 east with 4 beside it, 1 far), single (one next to you; "hurt": at a quarter health)
		local layout, hurt = rest:match("^(%S+)%s*(%S*)")
		local spots = ({
			front = { { 1, 0 }, { 1, -1 }, { 1, 1 }, { 2, 0 } },
			line = { { 1, 0 }, { 2, 0 }, { 3, 0 }, { 4, 0 }, { 5, 0 }, { 6, 0 }, { 7, 0 }, { 8, 0 } },
			ring = { { 1, 0 }, { 1, -1 }, { 0, -1 }, { -1, -1 }, { -1, 0 }, { -1, 1 }, { 0, 1 }, { 1, 1 }, { 2, 2 } },
			cluster = { { 3, 0 }, { 3, -1 }, { 3, 1 }, { 4, 0 }, { 2, 0 }, { 6, 0 } },
			single = { { 1, 0 } },
			far = { { 3, 0 } }, -- and your hands emptied: nothing but the spell can touch it
			-- FB22: one beside you, five inside the 7x7 but outside the 3x3, and one just outside the 7x7
			reach = { { 1, 0 }, { 2, 0 }, { 3, 0 }, { -3, -3 }, { 3, 3 }, { -2, 3 }, { 4, 0 } },
		})[layout]
		sp2[player:getId()] = { ids = {}, hp = {} }
		-- the nearest patch of open ground with nobody on it (the cases run side by side)
		local function open(q)
			for dx = -2, 9 do
				for dy = -3, 3 do
					local sp = Position(q.x + dx, q.y + dy, q.z)
					local tile = Tile(sp)
					if not tile or not tile:getGround() or tile:hasProperty(CONST_PROP_BLOCKSOLID) or tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) or tile:hasFlag(TILESTATE_PROTECTIONZONE) or not q:isSightClear(sp) then
						return false
					end
				end
			end
			for _, c in ipairs(Game.getSpectators(q, false, false, 12, 12, 8, 8)) do
				if c ~= player then
					return false
				end
			end
			return true
		end
		if layout == "far" then
			for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT, CONST_SLOT_AMMO }) do
				local it = player:getSlotItem(slot)
				if it then
					it:remove()
				end
			end
		end
		local p0, found = player:getPosition(), nil
		-- rings outward, three squares apart, up to 120 away: the map changes under these cases (a hamlet was built
		-- on two of their spots on 2026-12-21), so the spot is looked for, never assumed
		for r = 0, 120, 3 do
			for dx = -r, r, 3 do
				for dy = -r, r, 3 do
					if not found and math.max(math.abs(dx), math.abs(dy)) == r and open(Position(p0.x + dx, p0.y + dy, p0.z)) then
						found = Position(p0.x + dx, p0.y + dy, p0.z)
					end
				end
				if found then break end
			end
			if found then break end
		end
		if found and found ~= p0 then
			player:teleportTo(found, true)
		end
		local p = player:getPosition()
		player:setDirection(DIRECTION_EAST)
		local clear = 0
		for k, s in ipairs(spots or {}) do
			local sp = Position(p.x + s[1], p.y + s[2], p.z)
			local tile = Tile(sp)
			if tile and tile:getGround() and not tile:hasProperty(CONST_PROP_BLOCKSOLID) and p:isSightClear(sp) then
				clear = clear + 1
			end
			local m = Game.createMonster("Field Rat", sp, false, true)
			if m then
				if m.setMoveLocked then m:setMoveLocked(true) end
				m:setMaxHealth(20000)
				m:addHealth(20000)
				if hurt == "hurt" then
					m:addHealth(-15000)
				end
				table.insert(sp2[player:getId()].ids, m:getId())
				sp2[player:getId()].hp[m:getId()] = m:getHealth()
				if k == 1 and (layout == "single" or layout == "cluster" or layout == "far") then
					player:setTarget(m)
				end
			end
		end
		player:setMaxMana(math.max(player:getMaxMana(), 2000))
		player:addMana(player:getMaxMana())
		sp2[player:getId()].mana = player:getMana()
		SpireSpells.LAST[player:getId()] = nil
		logger.info("[LOADTEST] rv sp2set {} layout={} placed={} clear={} of={} level={}", player:getName(), layout, #sp2[player:getId()].ids, clear, #(spots or {}), player:getLevel())
	elseif cmd == "spstate" then -- SP2: what the last spell did to the laid-out rats
		local rec = sp2[player:getId()] or { ids = {}, hp = {} }
		local hit, total, held, slow, lastHit, burning = 0, 0, 0, 0, 0, 0
		for k, id in ipairs(rec.ids) do
			local c = Creature(id)
			local lost = rec.hp[id] - (c and c:getHealth() or 0)
			if lost > 0 then
				hit, total = hit + 1, total + lost
				lastHit = k == #rec.ids and 1 or 0
			end
			if c and c:getCondition(CONDITION_PARALYZE) then -- pinned or slowed by a spell
				held = held + 1
			end
			if c and c:getSpeed() < c:getBaseSpeed() and c:getSpeed() > c:getBaseSpeed() * 0.2 then
				slow = slow + 1
			end
			if c then
				rec.hp[id] = c:getHealth()
				burning = burning + (c:getCondition(CONDITION_FIRE) and 1 or 0)
			end
		end
		local last = SpireSpells.LAST[player:getId()] or {}
		logger.info("[LOADTEST] rv sp2state {} hit={} total={} lasthit={} held={} slow={} burning={} extra={} mult={} finale={} spent={} health={} level={}", player:getName(), hit, total, lastHit, held, slow, burning, last.extra or 0,
			math.floor((last.mult or 0) * 100 + 0.5), last.finale and 1 or 0, (rec.mana or 0) - player:getMana(), player:getHealth(), player:getLevel())
		player:addMana(player:getMaxMana())
		rec.mana = player:getMana()
		SpireSpells.LAST[player:getId()] = nil
	elseif cmd == "spheld" then -- FB22 "/rv spheld": how many of the laid-out rats your Challenge holds, nearest first
		local rec = sp2[player:getId()] or { ids = {} }
		local p, marks, held = player:getPosition(), {}, 0
		for _, id in ipairs(rec.ids) do
			local c = Creature(id)
			local h = SpireSpells.challenged[id]
			local on = c ~= nil and h ~= nil and h.caster == player:getId() and h.untilTime > os.time() and c:getTarget() == player
			held = held + (on and 1 or 0)
			local cp = c and c:getPosition()
			table.insert(marks, (cp and math.max(math.abs(cp.x - p.x), math.abs(cp.y - p.y)) or "?") .. (on and "+" or "-"))
		end
		-- any other monster near you (a boss brought with "/pilot spawn"): its name, distance and whether it is held
		local laid, others = {}, {}
		for _, id in ipairs(rec.ids) do laid[id] = true end
		for _, c in ipairs(SpireSpells.around(p, 6)) do
			if c:isMonster() and not laid[c:getId()] then
				local h = SpireSpells.challenged[c:getId()]
				local cp = c:getPosition()
				table.insert(others, c:getName() .. "@" .. math.max(math.abs(cp.x - p.x), math.abs(cp.y - p.y)) .. ((h and h.caster == player:getId() and c:getTarget() == player) and "+" or "-"))
			end
		end
		logger.info("[LOADTEST] rv spheld {} held={} of={} by_distance={} reach={} quest={} others={}", player:getName(), held, #rec.ids, table.concat(marks, ","),
			SpireQuests.hasChallengeReach(player) and SpireQuests.CHALLENGE_REACH or 1, player:getStorageValue(52543), table.concat(others, ";"))
	elseif cmd == "chgo" then -- FB22 "/rv chgo cass|highrest|boss": beside Bounty Warden Cass, to Highrest's temple (Floor 2
		-- is then reached), or a Gate Hound brought three steps east of you
		if rest == "boss" then
			local p = player:getPosition()
			local m = Game.createMonster("Gate Hound", Position(p.x + 3, p.y, p.z), false, true)
			logger.info("[LOADTEST] rv chgo {} boss={}", player:getName(), m and m:getPosition():getDistance(p) or -1)
		else
			local cass = Npc("Bounty Warden Cass")
			local to = rest == "cass" and cass and cass:getPosition() or WorldPoints.f2_temple
			if rest == "cass" then
				to = Position(to.x, to.y + 1, to.z)
			end
			player:teleportTo(to, true)
			logger.info("[LOADTEST] rv chgo {} to={} at={},{},{} reached={}", player:getName(), rest, player:getPosition().x, player:getPosition().y, player:getPosition().z, SpireBroker.reachedOf(player))
		end
	elseif cmd == "chquest" then -- FB22 "/rv chquest <1|2|3|clear>": that step of The Long Reach taken with its kills done (ready
		-- to report to Bounty Warden Cass), the steps before it finished; "clear" forgets all three
		local n = tonumber(rest)
		for i = 1, 3 do
			local q = SpireQuests.get("ch_" .. i)
			player:setStorageValue(q.storage, (n and i < n) and 3 or (n and i == n) and 2 or -1)
			player:setStorageValue(q.killStorage, (n and i <= n) and q.count or -1)
		end
		logger.info("[LOADTEST] rv chquest {} step={} reach={}", player:getName(), rest, SpireQuests.hasChallengeReach(player) and 1 or 0)
	elseif cmd == "spward" then -- SP2 "/rv spward <casts>": your shield as if cast that many times; logs its rank
		local row = SpireRanks.wardRow(player:getVocation():getBaseId())
		if row then
			player:kv():scoped(SpireRanks.KV):set(row.words, tonumber(rest) or 0)
		end
		player:setMaxMana(2000)
		player:addMana(2000)
		logger.info("[LOADTEST] rv spward {} rank={} shield={}", player:getName(), row and SpireRanks.of(player, row) or 0, player:getCondition(CONDITION_MANASHIELD) and 1 or 0)
	elseif cmd == "sphit" then -- SP2 "/rv sphit <damage> [mana]": a monster's hit of exactly that size (your mana set first if given)
		local dmg, mana = rest:match("^(%d+)%s*(%d*)")
		dmg = tonumber(dmg) or 100
		if tonumber(mana) then
			player:addMana(tonumber(mana) - player:getMana())
		end
		SpireSpells.wardWarned[player:getId()] = nil
		local p = player:getPosition()
		local m = Game.createMonster("Field Rat", Position(p.x + 1, p.y, p.z), false, true)
		local mana0, hp0 = player:getMana(), player:getHealth()
		if m then
			doTargetCombatHealth(m, player, COMBAT_PHYSICALDAMAGE, -dmg, -dmg, CONST_ME_NONE, ORIGIN_MELEE)
			m:remove()
		end
		logger.info("[LOADTEST] rv sphit {} mana={} health={} warned={} shield={}", player:getName(), mana0 - player:getMana(), hp0 - player:getHealth(),
			SpireSpells.wardWarned[player:getId()] and 1 or 0, player:getCondition(CONDITION_MANASHIELD) and 1 or 0)
	elseif cmd == "sprank" then -- SP2 "/rv sprank <spell words> [casts]": set a ranked spell's count (if given); logs it and what the spell list is told
		local words, n = rest:match("^(.-)%s*(%d*)$")
		local row
		for _, r in ipairs(SpireSpells.list) do
			if r.words == words then
				row = r
			end
		end
		if row and tonumber(n) then
			player:kv():scoped(SpireRanks.KV):set(row.words, tonumber(n))
		end
		local counts = {}
		for _, r in ipairs(SpireSpells.list) do
			if r.ranks then
				counts[r.words] = SpireRanks.casts(player, r)
			end
		end
		local pay = SpireRanks.payload(player:getLevel(), player:getVocation():getBaseId(), counts, SpireRanks.owner(player))
		local heldCount, heldStyle1 = 0, 0
		for _, r in ipairs(SpireSpells.list) do
			if pay.held[r.name] then
				heldCount = heldCount + 1
				heldStyle1 = heldStyle1 + ((r.style == 1) and 1 or 0)
			end
		end
		player:addMana(player:getMaxMana())
		local here = Tile(player:getPosition())
		logger.info("[LOADTEST] rv sprank {} casts={} rank={} listed={} nextlevel={} next={} words={} pz={} held={} heldstyle={} owed={} missing={}", player:getName(), row and SpireRanks.casts(player, row) or -1,
			row and SpireRanks.of(player, row) or 0, #pay.list, pay.nextLevel, (pay.nextName:gsub(" ", "_")), (words:gsub(" ", "_")),
			here and here:hasFlag(TILESTATE_PROTECTIONZONE) and 1 or 0, heldCount, heldStyle1, SpireSpells.owed[player:getId()] or 0, player:getMaxHealth() - player:getHealth())
	elseif cmd == "spdummy" then -- SP2 ranks: a creature that gives no experience in front of you, targeted (an Ember Sprite)
		local p = player:getPosition()
		local m = Game.createMonster("Ember Sprite", Position(p.x + 1, p.y, p.z), false, true)
		sp2[player:getId()] = sp2[player:getId()] or { ids = {}, hp = {} }
		if m then
			if m.setMoveLocked then m:setMoveLocked(true) end
			m:setMaxHealth(20000)
			m:addHealth(20000)
			table.insert(sp2[player:getId()].ids, m:getId())
			sp2[player:getId()].hp[m:getId()] = m:getHealth()
			player:setTarget(m)
		end
		logger.info("[LOADTEST] rv spdummy {} made={} experience={}", player:getName(), m and 1 or 0, m and m:getType():experience() or -1)
	elseif cmd == "fin" then -- SH4 "/rv fin <monster>": you wear a finisher whose picture strikes after 600 ms; the monster
		-- stands beside you, free to hit and walk, and your own weapon kills it: how long was its fall held, did a body
		-- lie there early, did it move or hurt you meanwhile, did you get the kill?
		local p = player:getPosition()
		local spot = Position(p.x + 1, p.y, p.z)
		SpireFinisher.wear(player, nil, { pieces = { CONST_ME_ENERGYAREA }, land = 600 })
		local m = Game.createMonster(rest, spot, false, true)
		if not m then
			logger.info("[LOADTEST] rv fin {} made=0", player:getName())
			return true
		end
		m:setHealth(30)
		player:setTarget(m)
		local mid, pid, worth = m:getId(), player:getId(), m:getType():experience()
		local xp, t0, heldAt, held, body, moved, hurt = player:getExperience(), systemTime(), nil, nil, 0, 0, 0
		local function bodies(q)
			local n = 0
			for _, it in ipairs(Tile(q):getItems() or {}) do
				if it:getType():isCorpse() then n = n + 1 end
			end
			return n
		end
		local at, before, health
		local function watch()
			local pl, c = Player(pid), Creature(mid)
			if not pl then return end
			if c and SpireFinisher.held[mid] then
				if not heldAt then
					heldAt, at, health = systemTime(), c:getPosition(), pl:getHealth()
					before = bodies(at)
				end
				body = math.max(body, bodies(at) - before)
				moved = c:getPosition() == at and moved or 1
				hurt = pl:getHealth() < health and 1 or hurt
			elseif not c or systemTime() - t0 > 20000 then
				local last = SpireFinisher.last -- the hold's own clock: this watch only looks about ten times a second
				held = heldAt and last.id == mid and last.struck and last.struck - last.from or 0
				logger.info("[LOADTEST] rv fin {} made=1 held={} early={} moved={} hurt={} body={} xp={} worth={} dead={}", pl:getName(), held,
					body, moved, hurt, at and bodies(at) - before or 0, pl:getExperience() - xp, worth, c and 0 or 1)
				return
			elseif not heldAt and c:getPosition():getDistance(pl:getPosition()) > 1 then -- hurt monsters run: bring it back to be hit
				local q = pl:getPosition()
				c:teleportTo(Position(q.x + 1, q.y, q.z))
				pl:setTarget(c)
			end
			addEvent(watch, 20)
		end
		watch()
	elseif cmd == "spmana" then -- SP2 ranks: your mana full again
		player:addMana(player:getMaxMana())
	elseif cmd == "spaim" then -- SP2: target the first rat only now, so the spell lands before the weapon's own hit
		local c = Creature(((sp2[player:getId()] or {}).ids or {})[1] or 0)
		if c then
			player:setTarget(c)
		end
	elseif cmd == "spclear" then
		for _, id in ipairs((sp2[player:getId()] or {}).ids or {}) do
			local c = Creature(id)
			if c then
				c:remove()
			end
		end
		sp2[player:getId()] = nil
	elseif cmd == "sppvp" then -- SP2 ranks: what your last signature cast did to a player (each hit as origin:before>after the rank is taken off)
		local last = SpireSpells.LAST[player:getId()] or {}
		local row
		for _, r in ipairs(SpireSpells.list) do
			if r.words == last.words then
				row = r
			end
		end
		logger.info("[LOADTEST] rv sppvp {} k={} hits={} casts={} rank={}", player:getName(), math.floor((last.pvpK or 0) * 100 + 0.5), last.pvp or "none",
			row and SpireRanks.casts(player, row) or -1, row and SpireRanks.of(player, row) or 0)
		SpireSpells.LAST[player:getId()] = nil
	elseif cmd == "spfriend" then -- SP2 ranks "/rv spfriend <come|full|monster|blow> <other player>": the other player is brought
		-- beside you, made whole, hit for 12 by a real monster, or hit for 12 by you (a friend's blow)
		local mode, name = rest:match("^(%a+)%s+(.+)$")
		local o = name and Player(name)
		if not o then
			logger.info("[LOADTEST] rv spfriend {} mode={} lost=-1 owed=-1 party=-1 missing=-1", player:getName(), mode or "none")
			return true
		end
		local hp0 = o:getHealth()
		if mode == "come" then
			local p = player:getPosition()
			o:teleportTo(Position(p.x + 1, p.y, p.z), true)
		elseif mode == "full" then
			o:addHealth(o:getMaxHealth())
		elseif mode == "monster" then
			local p = o:getPosition()
			local m = Game.createMonster("Field Rat", Position(p.x + 1, p.y, p.z), false, true)
			if m then
				doTargetCombatHealth(m, o, COMBAT_PHYSICALDAMAGE, -12, -12, CONST_ME_NONE, ORIGIN_MELEE)
				m:remove()
			end
		elseif mode == "blow" then
			doTargetCombatHealth(player, o, COMBAT_PHYSICALDAMAGE, -12, -12, CONST_ME_NONE, ORIGIN_MELEE)
		end
		local party = player:getParty()
		logger.info("[LOADTEST] rv spfriend {} mode={} lost={} owed={} party={} missing={}", player:getName(), mode, hp0 - o:getHealth(), SpireSpells.owed[o:getId()] or 0,
			(party ~= nil and o:getParty() == party) and 1 or 0, o:getMaxHealth() - o:getHealth())
	elseif cmd == "spfull" then -- SP2 ranks: your health comes back by itself (stands for natural regeneration)
		player:addHealth(player:getMaxHealth())
		logger.info("[LOADTEST] rv spfull {} missing={}", player:getName(), player:getMaxHealth() - player:getHealth())
	elseif cmd == "spself" then -- SP2 ranks "/rv spself <damage>": a wound no monster made (as a fire field's)
		local hp0 = player:getHealth()
		doTargetCombatHealth(0, player, COMBAT_FIREDAMAGE, -(tonumber(rest) or 30), -(tonumber(rest) or 30), CONST_ME_NONE)
		logger.info("[LOADTEST] rv spself {} health={}", player:getName(), hp0 - player:getHealth())
	elseif cmd == "sphurt" then -- SP2: you lose most of your health (for a heal test)
		player:addHealth(-(player:getHealth() - 20))
		logger.info("[LOADTEST] rv sp2hurt {} health={}", player:getName(), player:getHealth())
	elseif cmd == "where" then
		local p = player:getPosition()
		logger.info("[LOADTEST] rv where {} x={} y={} z={}", player:getName(), p.x, p.y, p.z)
	elseif cmd == "yardfight" then -- NR6: a new, classless character at the rat cellar's doorway with the practice club
		SpireYardFight.start(player, rest)
	elseif cmd == "ascend" then -- WA6: ascension at a GM-spawned stand-in Floor 2 boss, with real characters
		SpireWa6.run(player, rest)
	elseif cmd == "rwarmour" then -- RW2: kill an armour-dropping monster for real until its armour turns up
		SpireRw2.armour(player, rest)
	elseif cmd == "rwhound" then -- RW2: the Gate Hound's own rewards for a party, on a forced roll
		SpireRw2.hound(player, rest)
	elseif cmd == "rwquest" then -- RW2: a quest ready to report at its giver, then what the report handed over
		SpireRw2.quest(player, rest)
	elseif cmd == "yardcheese" then -- NR6(b): beat a real Pen Rat, eat the autolooted cheese, try the loot gate
		SpireYardCheese.start(player)
	elseif cmd == "npcspot" then -- NF1: stand next to pair n's (or "A|B"'s) first NPC, facing it, in hearing of the second
		SpireNpcPick.sendHome(SpireNpcPick.FLOORS)
		local all = SpireNpcPick.npcPairs(SpireNpcPick.FLOORS)
		local pr = all[tonumber(rest) or 0]
		local wantA, wantB = rest:match("^(.-)|(.+)$")
		if wantA then
			pr = nil
			for _, x in ipairs(all) do
				if x.a.name == wantA and x.b.name == wantB then
					pr = x
				end
			end
		end
		if pr then
			local a, b = Npc(pr.a.name), Npc(pr.b.name)
			a = a and a:getPosition() or pr.a.pos
			local spot, dir = pr.spot, pr.dir
			if b then -- the NPCs walk a step: stand where the first one is now
				local s2, d2 = SpireNpcPick.spotNear(Npc(pr.a.name) or Npc(pr.b.name), b)
				if s2 then
					spot, dir = s2, d2
				end
			end
			local na = Npc(pr.a.name)
			if wantA and na and b then
				-- naming the other: stand as near both as the floor allows, still facing the first, so the one named
				-- still hears "trade" after either of them wanders a step (NPCs listen 3 tiles out, walk 1 from home)
				local ap, bp, best = na:getPosition(), b:getPosition(), nil
				for dx = -2, 2 do
					for dy = -2, 2 do
						local s = Position(ap.x + dx, ap.y + dy, ap.z)
						local tl = Tile(s)
						if (dx ~= 0 or dy ~= 0) and tl and tl:isWalkable(false, false, false, false, true) and not tl:getHouse()
							and na:isInTalkRange(s) and b:isInTalkRange(s) then
							local far = math.max(s:getDistance(ap), s:getDistance(bp))
							local key = far * 100 + s:getDistance(ap) * 10 + (dx + 2) * 0.1 + (dy + 2) * 0.01
							if not best or key < best.key then
								best = { key = key, s = s, dx = -dx, dy = -dy }
							end
						end
					end
				end
				if best then
					spot = best.s
					if math.abs(best.dx) >= math.abs(best.dy) then
						dir = best.dx > 0 and DIRECTION_EAST or DIRECTION_WEST
					else
						dir = best.dy > 0 and DIRECTION_SOUTH or DIRECTION_NORTH
					end
				end
			end
			if Floors.at(spot) == 2 and not Floors.get(1).bossDeadAt then
				Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy
			end
			player:teleportTo(spot, true)
			player:setDirection(dir)
			logger.info("[LOADTEST] rv npcspot {} a={} b={} floor={} of={} bword={}", player:getName(), (pr.a.name:gsub(" ", "_")),
				(pr.b.name:gsub(" ", "_")), Floors.at(pr.a.pos) or 0, #all,
				SpireNpcPick.nameWords(pr.b.name)[#SpireNpcPick.nameWords(pr.b.name)])
		else
			logger.info("[LOADTEST] rv npcspot {} a=none named={} of={}", player:getName(), wantA and "yes" or "no", #all)
		end
	elseif cmd == "npcnear" or cmd == "npcat" then
		local DIRS = { n = DIRECTION_NORTH, e = DIRECTION_EAST, s = DIRECTION_SOUTH, w = DIRECTION_WEST }
		local spot, dir, who
		if cmd == "npcat" then
			local x, y, z, d = rest:match("^(%d+)%s+(%d+)%s+(%d+)%s+(%a)")
			spot, dir, who = x and Position(tonumber(x), tonumber(y), tonumber(z)), DIRS[d or ""], "spot"
		else
			local d, name = rest:match("^(%a+)%s+(.+)$")
			local n = name and Npc(name)
			who = name or "?"
			if n then
				local np = n:getPosition()
				for r = 1, 2 do
					for dy = -r, r do
						for dx = -r, r do
							local s = Position(np.x + dx, np.y + dy, np.z)
							local t = Tile(s)
							if not spot and math.max(math.abs(dx), math.abs(dy)) == r and t and t:isWalkable(false, false, false, false, true)
								and n:isInTalkRange(s) then
								spot = s
								if d == "away" then
									if math.abs(dx) >= math.abs(dy) then
										dir = dx > 0 and DIRECTION_EAST or DIRECTION_WEST
									else
										dir = dy > 0 and DIRECTION_SOUTH or DIRECTION_NORTH
									end
								else
									dir = DIRS[d:sub(1, 1)]
								end
							end
						end
					end
				end
			end
		end
		if spot and dir then
			if Floors.at(spot) == 2 and not Floors.get(1).bossDeadAt then
				Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy
			end
			local house = Tile(spot) and Tile(spot):getHouse()
			if house then -- house staff (a mansion's banker, a manor's steward) serve the household: own it (test copy only)
				house:setHouseOwner(player:getGuid())
			end
			player:teleportTo(spot, true)
			player:setDirection(dir)
		end
		local here = player:getPosition()
		logger.info("[LOADTEST] rv npcnear {} npc={} at={} dir={} stood={}", player:getName(), (tostring(who):gsub(" ", "_")),
			spot and string.format("%d,%d,%d", spot.x, spot.y, spot.z) or "none", dir or -1,
			string.format("%d,%d,%d", here.x, here.y, here.z))
	elseif cmd == "tourroom" then
		player:setStorageValue(SpireTownTour.quest().storage, -1)
		player:setStorageValue(SpireTownTour.quest().killStorage, -1)
		SpireTasks.cancel(player)
		SpireTownTour.arrive(player)
	elseif cmd == "tourstate" then
		local elka = Npc(SpireTownTour.ELKA)
		logger.info("[LOADTEST] rv tourstate {} state={} met={} rats={} room={} talking={} xp={}", player:getName(),
			SpireTownTour.state(player), SpireTownTour.count(SpireTownTour.mask(player)),
			SpireTasks.scope(player):get("active") == SpireTownTour.TASK and 1 or 0, SpireTownTour.inRoom(player:getPosition()) and 1 or 0,
			elka and elka:isInteractingWithPlayer(player) and 1 or 0, player:getExperience())
	elseif cmd == "goto" then
		local n = Npc(rest)
		if n then
			local p = n:getPosition()
			player:teleportTo(Position(p.x, p.y + 1, p.z), true)
			player:setDirection(DIRECTION_NORTH) -- facing the NPC, so it answers "hi" and not a neighbour (NF1's rule)
		end
		player:setBankBalance(player:getBankBalance() + 1000)
		state(player, "goto")
	elseif cmd == "crystalfloor" then
		local mode, x, y, z, item = rest:match("^(%a+)%s+(%d+)%s+(%d+)%s+(%d+)%s*(%d*)$")
		local iid = tonumber(item) or 3251 -- R10b: another floor's crystal (the Verdant one: 11454)
		local def = SpireCrystalData.byItem[iid]
		player:teleportTo(Position(tonumber(x), tonumber(y), tonumber(z)), true)
		local me = player:getPosition()
		local spot = Position(me.x - 1, me.y, me.z)
		for _, it in ipairs(Tile(spot) and Tile(spot):getItems() or {}) do
			it:remove()
		end
		local had = player:getItemCount(iid)
		if had > 0 then
			player:removeItem(iid, 1)
		end
		local placed = Game.createItem(iid, 1, spot)
		logger.info("[LOADTEST] rv crystalstack {} index={} top={}", player:getName(), Tile(spot):getThingIndex(placed),
			Tile(spot):getTopVisibleThing(player) and Tile(spot):getTopVisibleThing(player):getId() or 0)
		if mode == "fight" then
			local m = Game.createMonster("Meadow Wolf", Position(me.x, me.y + 1, me.z), true, true)
			if m then
				doTargetCombatHealth(m, player, COMBAT_PHYSICALDAMAGE, -5, -5, CONST_ME_NONE)
				m:remove()
			end
		end
		local choices = SpireCrystals.choices(def.floor or 1, player:getLevel(), "town")
		local town = SpireCrystals.townPos(def)
		local g = choices[2] and choices[2].pos or { 0, 0, 0 }
		logger.info("[LOADTEST] rv crystalfloor {} had={} spot={},{},{} town={},{},{} ground={},{},{} gid={}", player:getName(), had,
			spot.x, spot.y, spot.z, town.x, town.y, town.z, g[1], g[2], g[3], choices[2] and choices[2].id or "none")
	elseif cmd == "crystalcount" then
		local me = player:getPosition()
		local t = Tile(Position(me.x - 1, me.y, me.z))
		logger.info("[LOADTEST] rv crystalcount {} carried={} verdant={} x={} y={} z={}", player:getName(), player:getItemCount(3251),
			player:getItemCount(11454), me.x, me.y, me.z)
	elseif cmd == "chestprep" then
		local gid, alt = rest:match("^(%S+)%s*(%a*)$")
		player:kv():scoped("spirebound-chests"):remove(gid)
		if alt ~= "alt" then
			kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-chests-first"):remove(gid)
		end
		local c = WorldPoints["chest_" .. gid]
		player:teleportTo(Position(c.x, c.y + 1, c.z), true)
		state(player, "chestprep")
	elseif cmd == "wellvein" then
		local pos = WorldPoints.secret_s10
		kv.scoped("account"):scoped(tostring(player:getAccountId())):scoped("spirebound-secretgold"):remove("s10")
		local secrets = player:kv():scoped("spirebound-secrets")
		local function stepOn()
			secrets:remove("s10")
			player:teleportTo(Position(pos.x, pos.y + 2, pos.z), true)
			local before = player:getBankBalance() + player:getMoney()
			player:teleportTo(pos)
			return player:getBankBalance() + player:getMoney() - before
		end
		local first = stepOn()
		local second = stepOn()
		logger.info("[LOADTEST] rv wellvein {} first={} second={}", player:getName(), first, second)
	elseif cmd == "taskdone" then
		local rhen = Npc("Taskmaster Rhen")
		if rhen then
			local rp = rhen:getPosition()
			player:teleportTo(Position(rp.x, rp.y + 1, rp.z), true)
		end
		local s = SpireTasks.scope(player)
		local t = SpireTasks.get("t1_fieldrat")
		s:set("active", t.id)
		s:set("kills", t.count)
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		local filled = 0
		while bp and bp:getEmptySlots(false) > 0 and filled < 40 do
			bp:addItem(3003, 1) -- ropes: one per slot, until the backpack is full
			filled = filled + 1
		end
		local before = player:getBankBalance() + player:getMoney()
		local ok, text = SpireTasks.report(player)
		logger.info("[LOADTEST] rv taskdone {} ok={} reward={} gained={} free_slots={}", player:getName(), ok and 1 or 0, t.gold,
			player:getBankBalance() + player:getMoney() - before, bp and bp:getEmptySlots(false) or -1)
	elseif cmd == "bossreload" then
		local spot = WorldPoints.gate_hound_spawn
		local boss
		for _, c in ipairs(Game.getSpectators(spot, false, false, 8, 8, 8, 8)) do
			if c:getName() == "Gate Hound" then
				boss = c
			end
		end
		boss = boss or SpireBoss.spawn("Gate Hound")
		local kvs = player:kv():scoped("spirebound")
		kvs:remove("boss_credit_Gate Hound")
		player:teleportTo(Position(spot.x, spot.y + 2, spot.z), true)
		doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -300, -300, CONST_ME_NONE, ORIGIN_MELEE)   -- a real fight
		local hadRecord = SpireBoss.fights[boss:getId()] ~= nil
		SpireBoss.fights[boss:getId()] = nil                     -- what a script reload does to the fight record
		local hp = boss:getMaxHealth() * 3
		doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -hp, -hp, CONST_ME_NONE, ORIGIN_MELEE)
		local pid = player:getId()
		addEvent(function()
			local p = Player(pid)
			if p then
				logger.info("[LOADTEST] rv bossreload {} had_record={} credited={}", p:getName(), hadRecord and 1 or 0,
					p:kv():scoped("spirebound"):get("boss_credit_Gate Hound") ~= nil and 1 or 0)
			end
		end, 1000)
	elseif cmd == "hlprep" or cmd == "hlstate" then -- HL5: the Herd Road and Highrest's errands through the real NPCs
		if cmd == "hlprep" then
			if not Floors.get(1).bossDeadAt then
				Floors.recordClear(1, { "Loadbot" }, nil, 0) -- Floor 2 open on this test copy (floorsreset undoes it)
			end
			player:removeMoney(player:getMoney())
			player:setBankBalance(0)
			player:addMoney(1000)
		end
		local parts = {}
		for _, q in ipairs(SpireHighrest.CHAPTERS) do
			table.insert(parts, string.format("%s=%d:%d", q.id, SpireQuests.state(player, q), math.max(0, player:getStorageValue(q.killStorage))))
		end
		for _, q in ipairs(SpireQuests.list) do
			if q.floor == 2 and q.kind ~= "herd" then
				table.insert(parts, string.format("%s=%d", q.id, SpireQuests.state(player, q)))
			end
		end
		local titles = player:kv():scoped("spirebound-titles")
		local p = player:getPosition()
		logger.info("[LOADTEST] rv {} {} {} perk={} walker={} moot={} rest={} records={} crystal={} gold={} level={} x={} y={} z={} floortwo={}",
			cmd, player:getName(), table.concat(parts, " "), SpirePerks.get(player, 2) or "none",
			titles:get(SpireHighrest.TITLE) and 1 or 0, titles:get("Keeper of the Moot") and 1 or 0,
			titles:get("Bellringer of the Fallen") and 1 or 0, (function()
				local n = 0
				for _, r in ipairs(SpireHighrest.RECORDS) do
					if player:kv():scoped("spirebound-hr"):get("has_" .. r.id) then
						n = n + 1
					end
				end
				return n
			end)(), player:getItemCount(11454), player:getMoney() + player:getBankBalance(), player:getLevel(), p.x, p.y, p.z,
			Floors.isOpen(2) and 1 or 0)
	elseif cmd == "hlspot" or cmd == "hlcarry" then
		local what, object = rest:match("^(%a+)%s*(%a*)$")
		local key = cmd == "hlspot" and what or object
		local at = SpireHighrest.placed and SpireHighrest.placed[key]
		local file = "hl_" .. player:getName():gsub("%W", "_") .. ".txt"
		if at then
			local stand
			for _, d in ipairs({ { 1, 0 }, { 0, 1 }, { -1, 0 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }) do
				local t = Tile(Position(at.x + d[1], at.y + d[2], at.z))
				if not stand and t and t:getGround() and t:isWalkable(false, false, false, false, true) and not t:getTopCreature() then
					stand = Position(at.x + d[1], at.y + d[2], at.z)
				end
			end
			player:teleportTo(stand or at, true)
			local obj = Tile(at):getItemById(SpireHighrest.OBJECTS[key].item)
			local line
			if cmd == "hlspot" then
				line = string.format("%d %d %d %d %d", at.x, at.y, at.z, obj:getId(), Tile(at):getThingIndex(obj))
			else
				local d = SpireHighrest.ITEMS[what]
				local it = player:getItemById(d.id, true)
				if it and it:getActionId() == SpireHighrest.AID[what] then
					local here = player:getPosition()
					it:moveTo(here)
					local dropped = Tile(here):getItemById(d.id)
					line = string.format("%d %d %d %d %d %d %d %d %d %d", here.x, here.y, here.z, d.id, Tile(here):getThingIndex(dropped),
						at.x, at.y, at.z, obj:getId(), Tile(at):getThingIndex(obj))
				end
			end
			local f = line and io.open(file, "w")
			if f then
				f:write(line .. "\n")
				f:close()
			end
			logger.info("[LOADTEST] rv {} {} key={} line={}", cmd, player:getName(), key, line and line:gsub(" ", ",") or "none")
		else
			logger.info("[LOADTEST] rv {} {} key={} line=none", cmd, player:getName(), tostring(key))
		end
	elseif cmd == "hlgoto" then -- HL5: stand within talking distance of that NPC (behind a counter too: the nearest open tile)
		local n = Npc(rest)
		local spot
		if n then
			local c = n:getPosition()
			for d = 1, 2 do
				for dy = -d, d do
					for dx = -d, d do
						local t = not spot and math.max(math.abs(dx), math.abs(dy)) == d and Tile(Position(c.x + dx, c.y + dy, c.z))
						if t and t:getGround() and t:isWalkable(false, false, false, false, true) and not t:getTopCreature() then
							spot = Position(c.x + dx, c.y + dy, c.z)
						end
					end
				end
			end
			player:teleportTo(spot or Position(c.x, c.y + 1, c.z), true)
		end
		local p = player:getPosition()
		logger.info("[LOADTEST] rv hlgoto {} npc={} found={} x={} y={} z={}", player:getName(), (rest:gsub("%W", "_")), n and 1 or 0, p.x, p.y, p.z)
	elseif cmd == "hlskip" then -- HL5: the Herd Road's chapters before hr<n> done, hr<n> just taken (to test one chapter alone)
		local want = tonumber(rest) or 1
		for i, q in ipairs(SpireHighrest.CHAPTERS) do
			player:setStorageValue(q.storage, i < want and 3 or (i == want and 1 or -1))
			player:setStorageValue(q.killStorage, i == want and 0 or -1)
		end
		logger.info("[LOADTEST] rv hlskip {} chapter={}", player:getName(), want)
	elseif cmd == "hlcount" then -- HL5: how many of each item (by id) you carry, and your bank balance
		local parts = {}
		for id in rest:gmatch("%d+") do
			table.insert(parts, "c" .. id .. "=" .. player:getItemCount(tonumber(id)))
		end
		logger.info("[LOADTEST] rv hlcount {} {} bank={}", player:getName(), table.concat(parts, " "), player:getBankBalance())
	elseif cmd == "hlkill" then
		local n = 0
		for _, c in ipairs(Game.getSpectators(player:getPosition(), false, false, 4, 4, 4, 4)) do
			if c:isMonster() and c:getName() == "Mesa Wyrmling" then
				doTargetCombatHealth(player, c, COMBAT_PHYSICALDAMAGE, -c:getMaxHealth() * 3, -c:getMaxHealth() * 3, CONST_ME_NONE)
				n = n + 1
			end
		end
		logger.info("[LOADTEST] rv hlkill {} hit={}", player:getName(), n)
	elseif cmd == "hlboss" then
		local spot = WorldPoints[rest == "Horn Brute" and "f2_field_spawn" or "f2_boss_spawn"]
		local boss
		for _, c in ipairs(Game.getSpectators(spot, false, false, 14, 14, 14, 14)) do
			if c:getName() == rest then
				boss = c
			end
		end
		boss = boss or SpireBoss.spawn(rest)
		if boss then
			local bp = boss:getPosition()
			player:teleportTo(Game.getClosestFreeTile and Game.getClosestFreeTile(player, bp) or Position(bp.x, bp.y + 2, bp.z), true)
			local hp = boss:getMaxHealth() * 3
			doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -hp, -hp, CONST_ME_NONE, ORIGIN_MELEE)
		end
		logger.info("[LOADTEST] rv hlboss {} boss={}", player:getName(), boss and 1 or 0)
	elseif cmd == "skprep" then -- SK2 "/rv skprep <kills> [open]": a sword in hand, sword skill 80, that many counted kills, the season's list empty
		SpireGear.equip(player, "f1_vanguard_sword")
		local guard = 0
		while player:getSkillLevel(SKILL_SWORD) < SpireTwinFang.SWORD_SKILL and guard < 400 do
			player:addSkillTries(SKILL_SWORD, player:getVocation():getRequiredSkillTries(SKILL_SWORD, player:getSkillLevel(SKILL_SWORD) + 1))
			guard = guard + 1
		end
		kv.scoped("spirebound-twinfang"):set("holders", {}) -- (the test database only: this file never loads on the live server)
		if rest:find("open") then -- Floor 8's monsters stand near the trial: the test character must outlive the test
			player:setMaxHealth(1000000)
			player:addHealth(1000000)
		end
		if rest:find("open") then -- the trial is on Floor 8: open the way on this test copy ("/rv sktrial win" seals it again)
			for n = 1, 7 do
				if not Floors.get(n).bossDeadAt then
					Floors.recordClear(n, { "Loadbot" }, nil, 0)
				end
			end
			if SpireScope and not SpireScope.realFloorSealed then -- the friends-test scope seals Floors 3 and up: lifted for
				SpireScope.realFloorSealed = SpireScope.floorSealed -- this test server's process only, put back when the trial test ends
				SpireScope.floorSealed = function()
					return false
				end
			end
		end
		local kvs = player:kv():scoped("spirebound-twinfang")
		kvs:set("holder", false)
		kvs:set("kills", tonumber(rest:match("%d+")) or 0)
		logger.info("[LOADTEST] rv skprep {} sword={} kills={} blade={}", player:getName(), player:getSkillLevel(SKILL_SWORD), SpireTwinFang.kills(player),
			SpireTwinFang.blade(player) and 1 or 0)
	elseif cmd == "skkill" then -- SK2 "/rv skkill <monster> [n]": kill n real monsters (one if not said); the Twin Fang count and the daily goal after it
		-- "[n] [ms between kills]": 100 ms unless given (the CR5 crowd test uses a hunter's pace)
		local name, n, gap = rest:match("^(.-)%s+(%d+)%s+(%d+)$")
		if not name then
			name, n = rest:match("^(.-)%s*(%d*)$")
		end
		n = tonumber(n) or 1
		gap = tonumber(gap) or 100
		for i = 1, n do
			addEvent(function(pid)
				local p = Player(pid)
				local m = p and Game.createMonster(name, p:getPosition(), true, true)
				if m then
					doTargetCombatHealth(p, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
				end
			end, (i - 1) * gap, player:getId())
		end
		addEvent(function(pid)
			local p = Player(pid)
			if p then
				local b = (SpirePath.state(p).buckets or {}).d_first or {}
				logger.info("[LOADTEST] rv skkill {} kills={} daily={} dailydone={} points={} skills={}", p:getName(), SpireTwinFang.kills(p), b.c or 0,
					b.done and 1 or 0, SpirePath.state(p).points or 0, SwordSkills and 1 or 0)
			end
		end, n * gap + 500, player:getId())
	elseif cmd == "sktrial" then -- SK2: step on the trial tile; does the Warden rise? ("/rv sktrial win": and beat it)
		local tp = WorldPoints.twin_fang_trial
		player:teleportTo(tp)
		addEvent(function(pid, win)
			local p = Player(pid)
			if not p then
				return
			end
			local warden
			for _, c in ipairs(Game.getSpectators(tp, false, false, 8, 8, 8, 8)) do
				if c:isMonster() and c:getName() == "Twin Fang Warden" then
					warden = c
				end
			end
			logger.info("[LOADTEST] rv sktrial {} warden={} ontile={} kills={}", p:getName(), warden and 1 or 0, p:getPosition() == tp and 1 or 0, SpireTwinFang.kills(p))
			if warden and win then
				doTargetCombatHealth(p, warden, COMBAT_PHYSICALDAMAGE, -warden:getMaxHealth() * 3, -warden:getMaxHealth() * 3, CONST_ME_NONE)
			elseif warden then
				warden:remove()
			end
			addEvent(function()
				local q = Player(pid)
				if q then
					local own = 0
					for _, name in ipairs({ "Twin Fang Rush", "Crossed Fangs", "Fang Storm", "Arc Slash" }) do
						own = own + (Spell(name) and 1 or 0)
					end
					logger.info("[LOADTEST] rv skafter {} holder={} abilities={} title={}", q:getName(), SpireTwinFang.has(q) and 1 or 0, own,
						q:kv():scoped("spirebound-titles"):get("Twin Fang") and 1 or 0)
				end
				if win then -- the test is over: seal the floors "skprep open" opened (the boot test shares this database)
					for n = 1, 10 do
						Floors.reset(n)
					end
					kv.scoped("spirebound-twinfang"):set("holders", {})
					if SpireScope and SpireScope.realFloorSealed then
						SpireScope.floorSealed, SpireScope.realFloorSealed = SpireScope.realFloorSealed, nil
					end
				end
			end, 800)
		end, 3000, player:getId(), rest == "win")
	elseif cmd == "loot" then -- "/rv loot <monster> <n>": kill n real monsters; how many coins reached the bank and the bag?
		local name, n = rest:match("^(.-)%s+(%d+)$")
		n = tonumber(n) or 1
		local pid, start = player:getId(), player:getBankBalance() + player:getMoney()
		for i = 1, n do
			addEvent(function()
				local p = Player(pid)
				local m = p and Game.createMonster(name, p:getPosition(), true, true)
				if m then
					doTargetCombatHealth(p, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE)
				end
			end, i * 150)
		end
		addEvent(function()
			local p = Player(pid)
			if p then
				logger.info("[LOADTEST] rv loot {} kills={} coins={} botting={}", p:getName(), n, p:getBankBalance() + p:getMoney() - start, SpireCavebot.botting(p) and 1 or 0)
			end
		end, n * 150 + 2500)
	end
	return true
end
rv:separator(" ")
rv:groupType("normal")
rv:register()

-- HL5: every answer a Highrest person gives a test character (lib/spirebound/highrest.lua), for tools/loadtest.py
if SpireHighrest and SpireHighrest.talk then
	local realTalk = SpireHighrest.talk
	SpireHighrest.talk = function(npc, handler, player, msg, name)
		local handled = realTalk(npc, handler, player, msg, name)
		if player and isBot(player) then
			logger.info("[LOADTEST] rv hltalk {} npc={} word={} handled={}", player:getName(), (tostring(name):gsub("%W", "_")),
				(tostring(msg):gsub("%W", "_")), handled and 1 or 0)
		end
		return handled
	end
end

-- night run 2026-12-23: the bank balance any NPC tells a test character (Banker Ansel was thought silent)
local balanceHook = GlobalEvent("SpireReviewNpcBalance")
function balanceHook.onStartup()
	if NpcHandler and NpcHandler.say and not SpireReviewBalanceHooked then
		SpireReviewBalanceHooked = true
		local say = NpcHandler.say
		function NpcHandler:say(message, npc, player, ...)
			local amount = type(message) == "string" and message:match("balance is ([%d,]+) gold")
			if amount and npc and player and Player(player) and isBot(Player(player)) then
				logger.info("[LOADTEST] rv npcbalance {} npc={} gold={}", Player(player):getName(),
					(Npc(npc) and Npc(npc):getName() or "?"):gsub(" ", "_"), (amount:gsub(",", "")))
			end
			return say(self, message, npc, player, ...)
		end
	end
	return true
end
balanceHook:register()

-- NF1: which NPC answered a test character's greeting, and whose shop window opened (scripts/spirebound/npc_pick.lua)
SpireNpcPick = SpireNpcPick or { bids = {}, handlers = {}, listeners = {}, tradeListeners = {} } -- (npc_pick.lua loads after this file)
SpireNpcPick.listeners.review = function(player, winner, bids, why)
	if isBot(player) then
		logger.info("[LOADTEST] rv npcgreet {} winner={} bids={} why={}", player:getName(), (tostring(winner):gsub(" ", "_")), bids, why)
	end
end
SpireNpcPick.tradeListeners.review = function(player, npcName)
	if isBot(player) then
		logger.info("[LOADTEST] rv npcshop {} npc={}", player:getName(), (npcName:gsub(" ", "_")))
	end
end

-- NR6: the Arrival Yard's rat cellar, fought for real. "/rv yardfight <seconds> <careful|careless> [potion]": the
-- character becomes what a new player is in the yard (level 1, no class, 150 health, the practice club in hand, the
-- yard's one health potion), stands on the tile in front of the stair room's safe doorway and fights the real rats with
-- the engine's own melee. Careful: it only fights what reaches it, drinks the potion at a third of its health (when it
-- has one), and steps back into the safe stair room below 40% to rest until 90%. Careless: it stands and fights.
SpireYardFight = SpireYardFight or { runs = {} }
local YF = SpireYardFight

local function ratsNextTo(pos)
	local out = {}
	for _, c in ipairs(Game.getSpectators(pos, false, false, 1, 1, 1, 1) or {}) do
		if c:isMonster() and c:getName() == "Pen Rat" then
			out[#out + 1] = c
		end
	end
	return out
end

local yfDeath = CreatureEvent("SpireYardFightDeath")
function yfDeath.onDeath(player)
	local r = YF.runs[player:getId()]
	if r then
		r.died = r.died + 1
	end
	return true
end
yfDeath:register()

function YF.start(player, rest)
	local secs, mode, pot = rest:match("^(%d+)%s+(%a+)%s*(%a*)")
	local door = WorldPoints.tutorial_cellar_door
	local front = Position(door.x, door.y + 1, door.z)
	local safe = WorldPoints.stairs_granary and Position(WorldPoints.stairs_granary.x, WorldPoints.stairs_granary.y + 2, door.z) or door
	player:setVocation(Vocation(0))
	player:setMaxHealth(150)
	player:addHealth(150)
	for slot = CONST_SLOT_FIRST, CONST_SLOT_LAST do
		local it = player:getSlotItem(slot)
		if it and slot ~= CONST_SLOT_BACKPACK then
			it:remove()
		end
	end
	local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
	if bp then
		for i = bp:getSize() - 1, 0, -1 do
			local it = bp:getItem(i)
			if it then
				it:remove()
			end
		end
	end
	player:addItem(3270, 1, true, 1, CONST_SLOT_LEFT)
	if pot == "potion" then
		player:addItem(266, 1)
	end
	player:registerEvent("SpireYardFightDeath")
	player:teleportTo(front, true)
	local r = { careful = mode == "careful", idle = mode == "idle", untilT = os.time() + (tonumber(secs) or 120), died = 0, kills = 0, minhp = 150,
		maxadj = 0, rests = 0, potions = 0, front = front, safe = safe, resting = false, hits = 0, startExp = player:getExperience() }
	YF.runs[player:getId()] = r
	local pid = player:getId()
	local function tick()
		local p = Player(pid)
		if not p then
			return
		end
		local pos = p:getPosition()
		if os.time() >= r.untilT then
			p:setTarget(nil)
			logger.info("[LOADTEST] rv yardfight {} careful={} died={} kills={} minhp={} maxadj={} rests={} potions={} level={} hp={} exp={} taken={}",
				p:getName(), r.careful and 1 or 0, r.died, r.kills, r.minhp, r.maxadj, r.rests, r.potions, p:getLevel(), p:getHealth(),
				p:getExperience() - r.startExp, r.taken or 0)
			YF.runs[pid] = nil
			return
		end
		addEvent(tick, 500)
		local hp, max = p:getHealth(), p:getMaxHealth()
		r.minhp = math.min(r.minhp, hp)
		if r.lasthp and hp < r.lasthp then
			r.taken = (r.taken or 0) + (r.lasthp - hp)
		end
		r.lasthp = hp
		if r.died > (r.seenDeaths or 0) then -- respawned in town: back to the doorway, as a player would come back
			r.seenDeaths = r.died
			r.resting = false
			p:teleportTo(r.front, true)
			return
		end
		local adj = ratsNextTo(pos)
		r.maxadj = math.max(r.maxadj, #adj)
		if r.careful then
			if not r.resting and hp < max / 3 and p:getItemCount(266) > 0 then
				p:removeItem(266, 1) -- the yard's health potion (what it heals: the potion's own numbers)
				p:addHealth(math.random(125, 175))
				r.potions = r.potions + 1
				return
			end
			if not r.resting and hp < max * 0.4 then
				r.resting = true
				r.rests = r.rests + 1
				p:setTarget(nil)
				p:teleportTo(r.safe, true) -- (a step through the doorway into the safe room)
				return
			end
			if r.resting then
				if hp >= max * 0.9 then
					r.resting = false
					p:teleportTo(r.front, true)
				end
				return
			end
		end
		if r.idle then
			return
		end
		local t = p:getTarget()
		if t and t:getHealth() <= 0 then
			t = nil
		end
		local tc = r.target and Creature(r.target)
		if r.target and (not tc or tc:getHealth() <= 0) then
			if not tc or tc:getPosition():getDistance(pos) <= 1 then
				r.kills = r.kills + 1
			end
			r.target = nil
		end
		if not t and #adj > 0 then
			table.sort(adj, function(x, y) return x:getHealth() < y:getHealth() end)
			p:setTarget(adj[1])
			r.target = adj[1]:getId()
			r.hits = r.hits + 1
		end
	end
	addEvent(tick, 500)
end

-- NR6(b): "/rv yardcheese": the character becomes a new, classless player in the rat cellar with the tutorial undone,
-- beats a real Pen Rat (the kill is credited to it, so the engine's autoloot runs), eats every cheese it carries two
-- seconds later, before reaching any gate, and asks the loot gate whether it would open. Logs what happened.
SpireYardCheese = SpireYardCheese or {}
function SpireYardCheese.start(player)
	local door = WorldPoints.tutorial_cellar_door
	player:setVocation(Vocation(0))
	local tut = player:kv():scoped("spirebound-tutorial")
	for _, s in ipairs(SpireTutorial.STEPS) do
		tut:remove(s)
	end
	player:removeItem(SpireTutorial.CHEESE, player:getItemCount(SpireTutorial.CHEESE))
	local front = Position(door.x, door.y + 1, door.z)
	player:teleportTo(front, true)
	local rat
	for _, c in ipairs(Game.getSpectators(front, false, false, 8, 8, 8, 8) or {}) do
		if c:isMonster() and c:getName() == "Pen Rat" then
			rat = c
			break
		end
	end
	rat = rat or Game.createMonster("Pen Rat", front, true, true)
	local pid = player:getId()
	if not rat then
		logger.info("[LOADTEST] rv yardcheese {} rat=0", player:getName())
		return
	end
	doTargetCombatHealth(pid, rat, COMBAT_PHYSICALDAMAGE, -1000, -1000, CONST_ME_NONE)
	addEvent(function()
		local p = Player(pid)
		if not p then
			return
		end
		local got = p:getItemCount(SpireTutorial.CHEESE)
		p:removeItem(SpireTutorial.CHEESE, got) -- eaten on the way, before any gate looks at the backpack
		addEvent(function()
			local q = Player(pid)
			if not q then
				return
			end
			local open = SpireTutorial.gateOpen("loot", function(s) return SpireTutorial.done(q, s) end)
			logger.info("[LOADTEST] rv yardcheese {} rat=1 kill={} cheese={} left={} gate={}", q:getName(),
				SpireTutorial.done(q, "kill") and 1 or 0, got, q:getItemCount(SpireTutorial.CHEESE), open and 1 or 0)
		end, 500)
	end, 2000)
end

-- RW2: rewards worth keeping, seen with real characters on the test copy.
SpireRw2 = SpireRw2 or {}

local function countIn(container, id)
	local n = 0
	for i = 0, container:getSize() - 1 do
		local it = container:getItem(i)
		if it then
			if it:getId() == id then
				n = n + it:getCount()
			end
			if it:isContainer() then
				n = n + countIn(it, id)
			end
		end
	end
	return n
end

local function countReward(container, rid)
	local n = 0
	for i = 0, container:getSize() - 1 do
		local it = container:getItem(i)
		if it then
			if it:getCustomAttribute("sb_reward") == rid then
				n = n + 1
			end
			if it:isContainer() then
				n = n + countReward(it, rid)
			end
		end
	end
	return n
end

local function inCorpses(pos, id)
	local n = 0
	local t = Tile(pos)
	for _, it in ipairs(t and t:getItems() or {}) do
		if it:isContainer() then
			n = n + countIn(it, id)
		end
	end
	return n
end

-- "/rv rwarmour <item id> <tries> <monster name>": the monster is made beside the character and beaten with the
-- character's credit (the engine rolls its loaded loot, autoloot takes what fits), up to <tries> times, until the
-- armour piece is in the corpse or the backpack. Logs where it was found.
function SpireRw2.armour(player, rest)
	local iid, tries, name = rest:match("^(%d+)%s+(%d+)%s+(.+)$")
	iid, tries = tonumber(iid), tonumber(tries)
	local pid = player:getId()
	local spot = player:getPosition()
	local before = player:getItemCount(iid)
	local kills, i = 0, 0
	local function step()
		local p = Player(pid)
		if not p then
			return
		end
		i = i + 1
		local m = Game.createMonster(name, Position(spot.x + 1, spot.y, spot.z), true, true)
		if not m then
			logger.info("[LOADTEST] rv rwarmour {} made=0", p:getName())
			return
		end
		local where = m:getPosition()
		doTargetCombatHealth(pid, m, COMBAT_PHYSICALDAMAGE, -m:getMaxHealth() * 3, -m:getMaxHealth() * 3, CONST_ME_NONE, ORIGIN_MELEE)
		kills = kills + 1
		addEvent(function()
			local q = Player(pid)
			if not q then
				return
			end
			local corpse, bag = inCorpses(where, iid), q:getItemCount(iid) - before
			if corpse + bag > 0 or i >= tries then
				logger.info("[LOADTEST] rv rwarmour {} made=1 item={} kills={} corpse={} backpack={}", q:getName(), iid, kills, corpse, bag)
				return
			end
			-- clear the corpse away, then the next one
			local t = Tile(where)
			for _, it in ipairs(t and t:getItems() or {}) do
				if it:isContainer() then
					it:remove()
				end
			end
			step()
		end, 600)
	end
	step()
end

-- "/rv rwhound prep" (each party member): forced lucky rolls, no reward counts or aura yet, beside the Gate Hound.
-- "/rv rwhound kill" (the leader): every member of the leader's party hits the real Gate Hound for an equal share and
-- the last hit kills it, so the boss death path credits them all. "/rv rwhound check": what each one now owns.
local HOUND_AURA = "embers_of_the_pass"
function SpireRw2.hound(player, rest)
	local rows = SpireRewardData.boss["Gate Hound"]
	local spot = WorldPoints.gate_hound_spawn
	if rest == "prep" then
		SpireRewards.testRolls[player:getName()] = 0.0
		for _, row in ipairs(rows) do
			player:kv():scoped("spirebound-rewards"):remove("b_" .. row.id)
		end
		SpireAuras.take(player, HOUND_AURA)
		player:kv():scoped("spirebound"):remove("boss_credit_Gate Hound")
		-- a free tile round the hound (the CR5 crowd brings 20 fighters; a taken tile would leave one out of sight)
		local placed = false
		for r = 2, 6 do
			for dx = -r, r do
				for dy = -r, r do
					local t = not placed and (math.abs(dx) == r or math.abs(dy) == r) and Tile(Position(spot.x + dx, spot.y + dy, spot.z))
					if t and t:getGround() and t:isWalkable(false, false, false, false, true) and not t:getTopCreature() then
						player:teleportTo(t:getPosition(), true)
						placed = true
					end
				end
			end
		end
		if not placed then
			player:teleportTo(Position(spot.x + (player:getGuid() % 3) - 1, spot.y + 2, spot.z), true)
		end
		logger.info("[LOADTEST] rv rwhound {} step=prep", player:getName())
	elseif rest == "kill" then
		local boss
		for _, c in ipairs(Game.getSpectators(spot, false, false, 8, 8, 8, 8)) do
			if c:getName() == "Gate Hound" then
				boss = c
			end
		end
		boss = boss or SpireBoss.spawn("Gate Hound")
		local party = player:getParty()
		local members = { player }
		for _, m in ipairs(party and party:getMembers() or {}) do
			table.insert(members, m)
		end
		if party and party:getLeader() and party:getLeader():getId() ~= player:getId() then
			table.insert(members, party:getLeader())
		end
		local share = math.ceil(boss:getMaxHealth() / #members) + 1
		for _, m in ipairs(members) do
			if boss and not boss:isRemoved() then
				doTargetCombatHealth(m, boss, COMBAT_PHYSICALDAMAGE, -share, -share, CONST_ME_NONE, ORIGIN_MELEE)
			end
		end
		if boss and not boss:isRemoved() then
			doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -boss:getMaxHealth(), -boss:getMaxHealth(), CONST_ME_NONE, ORIGIN_MELEE)
		end
		logger.info("[LOADTEST] rv rwhound {} step=kill party={} dead={}", player:getName(), #members, (not boss or boss:isRemoved()) and 1 or 0)
	elseif rest == "check" then
		local got = {}
		for _, row in ipairs(rows) do
			if row.kind ~= "aura" then -- counted by the boss's own mark, in the backpack and the Store Inbox
				local n = 0
				for _, c in ipairs({ player:getSlotItem(CONST_SLOT_BACKPACK), player:getStoreInbox() }) do
					if c then
						n = n + countReward(c, row.id)
					end
				end
				table.insert(got, row.id .. ":" .. n)
			end
		end
		SpireRewards.testRolls[player:getName()] = nil
		logger.info("[LOADTEST] rv rwhound {} step=check items={} aura={} credited={}", player:getName(), table.concat(got, ","),
			SpireAuras.has(player, HOUND_AURA) and 1 or 0, player:kv():scoped("spirebound"):get("boss_credit_Gate Hound") ~= nil and 1 or 0)
		SpireAuras.take(player, HOUND_AURA)
	end
end

-- "/rv rwquest <quest id>": the quest taken and its kills done (ready to report), its keepsake not yet owned, standing
-- facing its giver. "/rv rwquest check <quest id>": the quest's state and whether the keepsake is now the character's.
function SpireRw2.quest(player, rest)
	local check, qid = rest:match("^(check)%s+(%S+)$")
	qid = qid or rest
	local q = SpireQuests.get(qid)
	local keep = SpireRewardData.quests[qid]
	if not q or not keep then
		logger.info("[LOADTEST] rv rwquest {} found=0", player:getName())
		return
	end
	if not check then
		player:kv():scoped("spirebound-rewards"):remove("q_" .. qid)
		if keep.kind == "keepsake" then
			SpireKeepsakes.forget(player, keep.id)
		end
		player:setStorageValue(q.storage, 2)
		player:setStorageValue(q.killStorage, q.count or 0)
		local n = Npc(q.giver)
		if n then
			local g = n:getPosition()
			player:teleportTo(Position(g.x, g.y + 1, g.z), true)
			player:setDirection(DIRECTION_NORTH)
		end
		logger.info("[LOADTEST] rv rwquest {} found=1 giver={}", player:getName(), n and 1 or 0)
	else
		local item = keep.kind == "keepsake" and SpireKeepsakes.get(keep.id).item or 0
		logger.info("[LOADTEST] rv rwquestcheck {} state={} keepsake={} carried={}", player:getName(), player:getStorageValue(q.storage),
			keep.kind == "keepsake" and SpireKeepsakes.has(player, keep.id) and 1 or 0, item > 0 and player:getItemCount(item) or 0)
	end
end

-- WA6: "/rv wa6 prep": an awakened Hearthguard Sword at familiarity 10, tier 5, bonded to the character, in its hand.
-- "/rv wa6 kill <partner>": a stand-in Floor 2 boss (a Bristle Boar counted as the boss) beside the character; the
-- partner deals 5% of its health, the character the rest (the engine's damage map decides the shares).
-- "/rv wa6 check": the weapon in hand, its power, the title. "/rv wa6 swap": the ascended weapon into the backpack and a
-- Hearthguard Axe at familiarity 3 in hand (to lay the ascended one to rest). "/rv wa6 rested": what that did.
SpireWa6 = SpireWa6 or {}
function SpireWa6.run(player, rest)
	local cmd, arg = rest:match("^(%a+)%s*(.*)$")
	local A = SpireAscension
	if cmd == "prep" then
		for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
			local old = player:getSlotItem(slot)
			if old then
				old:remove()
			end
		end
		player:kv():scoped("spirebound-titles"):remove(A.TITLE)
		local item = SpireGear.create("f1_vanguard_sword", "average")
		item:setCustomAttribute("sb_bond", player:getGuid())
		SpireGear.setState(item, { tier = 5, awakened = true, famPoints = A.pointsFor(10, 1) })
		player:addItemEx(item, false, CONST_SLOT_LEFT, FLAG_NOLIMIT)
		logger.info("[LOADTEST] rv ascend {} step=prep power={}", player:getName(), math.floor(SpireGear.power(SpireGear.state(item)) * 1000 + 0.5))
	elseif cmd == "kill" then
		local pos = player:getPosition()
		local boss = Game.createMonster("Bristle Boar", Position(pos.x + 1, pos.y, pos.z), true, true)
		A.standIn(boss, 2)
		local partner = Player(arg)
		local hp = boss:getMaxHealth()
		if partner then
			doTargetCombatHealth(partner, boss, COMBAT_PHYSICALDAMAGE, -math.floor(hp * 0.02), -math.floor(hp * 0.02), CONST_ME_NONE, ORIGIN_MELEE)
		end
		doTargetCombatHealth(player, boss, COMBAT_PHYSICALDAMAGE, -hp * 2, -hp * 2, CONST_ME_NONE, ORIGIN_MELEE)
		local last = A.lastStandIn or {}
		local sh = {}
		for name, v in pairs(last.shares or {}) do
			table.insert(sh, (name:gsub(" ", "_")) .. ":" .. math.floor(v * 100 + 0.5))
		end
		logger.info("[LOADTEST] rv ascend {} step=kill partner={} shares={}", player:getName(), partner and 1 or 0, table.concat(sh, ","))
	elseif cmd == "check" then
		local sh = {}
		for name, v in pairs((A.lastStandIn or {}).shares or {}) do
			table.insert(sh, (name:gsub(" ", "_")) .. ":" .. math.floor(v * 1000 + 0.5))
		end
		logger.info("[LOADTEST] rv ascend {} step=shares shares={}", player:getName(), table.concat(sh, ","))
		local item = SpireGear.mainWeapon(player)
		local s = item and SpireGear.state(item)
		-- WA8: the character's own Discoveries page (the !finds dialog's text) shows the ascension at its foot
		local page = table.concat(SpireDiscoveries.lines(player, 1), "\n")
		local onpage = item and page:find(player:getName() .. ": ", 1, true) and page:find("Ascended weapons:", 1, true) and 1 or 0
		logger.info("[LOADTEST] rv ascend {} step=page onpage={}", player:getName(), onpage)
		logger.info("[LOADTEST] rv ascend {} step=check ascended={} name={} power={} title={} carved={}", player:getName(),
			s and s.ascended and 1 or 0, item and (item:getName():gsub(" ", "_")) or "none", s and math.floor(SpireGear.power(s) * 1000 + 0.5) or 0,
			player:kv():scoped("spirebound-titles"):get(A.TITLE) and 1 or 0,
			item and (item:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ""):find("Ascended by " .. player:getName(), 1, true) and 1 or 0)
	elseif cmd == "swap" then
		local asc = player:getSlotItem(CONST_SLOT_LEFT)
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		if asc and bp then
			asc:moveTo(bp)
		end
		local axe = SpireGear.create("f1_vanguard_axe", "average")
		axe:setCustomAttribute("sb_bond", player:getGuid())
		SpireGear.setState(axe, { famPoints = A.pointsFor(3, 1) })
		player:addItemEx(axe, false, CONST_SLOT_LEFT, FLAG_NOLIMIT)
		local n = Npc("Weaponsmith Garrick")
		if n then
			local q = n:getPosition()
			player:teleportTo(Position(q.x, q.y + 1, q.z), true)
			player:setDirection(DIRECTION_NORTH)
		end
		logger.info("[LOADTEST] rv ascend {} step=swap", player:getName())
	elseif cmd == "rested" then
		local cur = SpireGear.mainWeapon(player)
		local bp = player:getSlotItem(CONST_SLOT_BACKPACK)
		local rested = 0
		for i = 0, bp and bp:getSize() - 1 or -1 do
			local it = bp:getItem(i)
			local s = it and SpireGear.state(it)
			if s and s.ascended and s.rested then
				rested = rested + 1
			end
		end
		logger.info("[LOADTEST] rv ascend {} step=rested rested={} fam={}", player:getName(), rested, cur and SpireGear.state(cur).fam or -1)
	end
end
