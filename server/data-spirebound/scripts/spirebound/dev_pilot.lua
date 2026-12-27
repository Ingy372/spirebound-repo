-- The test autopilot (tools/autopilot.py, client module game_autopilot): lets Claude's test characters jump to the
-- start of a test route and heal between runs, so a run tests the place, not the walk there.
-- Only works on the local test account whose e-mail is autopilot@localhost (server/sql/dev_accounts.sql). The sign-up
-- page refuses any e-mail without a real domain, so no player can ever have that account; for everyone else the words
-- are ordinary chat.
--   /pilot jump x, y, z    go there
--   /pilot heal            full health and mana
--   /pilot level n         (gear tests) set your level
--   /pilot mode m          (RV2 pace tests) normal, hardcore or deathgame
--   /pilot cavebot on|off  (RV2 pace tests) the server counts the cavebot as on
--   /pilot rare            (RV3) wear your class's Floor 1 rare weapon
--   /pilot fishlegend      (AD1b) your next catch is the floor's legendary fish
--   /pilot wearaddons      (6.5c) wear the addons you own for your outfit
--   /pilot gearreset       (gear tests) forget the barracks weapon, style and trophies; drop Spirebound gear
--   /pilot spawn name, n, hp   (spell tests) top up to n monsters of that name around you, each with hp health
--   /pilot clear           remove every monster within 9 tiles
--   /pilot give id, n      items into the backpack (says if they did not fit)
--   /pilot mount [id]      (mount art checks) that mount for this test account, and up on it (1 = the Dun Fell Pony)
--   /pilot emptybag        (M1 tests) empty the backpack
--   /pilot pvphit          (M5 tests) start the player-fight lock, as if a player had hit you
--   /pilot playtime n      (RV6 tests) count as having played n seconds (test characters otherwise skip the 2-hour shield)
--   /pilot hp n            set your health (PvP tests)
--   /pilot beacon n        (M1 tests) put out every fire of floor n's Beacon
--   /pilot pardon          clear skulls and unjust kills from test fights
--   /pilot arena join|go|stop   a Wild PvP arena event with just the test characters
--   /pilot arena solo|open|unban   (M4 tests) you and an absent dummy; sign-ups only; lift a deserter ban
--   /pilot wall id, n      a wall item (vine 2130, barrier 2128) n tiles ahead of you
--   /pilot unsummon        send your summons away
--   /pilot logout          leave the game at once (even right after a fight)
--   /pilot final p f       (style tests) path p and final style f chosen and finished
--   /pilot path key        (style tests) that path chosen and finished (its ability ready)
--   /pilot quest id state  (quest tests) set a quest's state; taking a delivery also gives its item
--   /pilot kit             (HB) the test kit: a Ranger wears a quiver of arrows in its shield hand
--   /pilot mastery n       (style tests) Mastery n of the first stage, no path, no stance
--   /pilot stairkey [off]  (boss tests) the Axe-Lord's hall opens without the Stair Key's three pieces
--   /pilot newbie          (tutorial tests) become a brand-new character again: no path, no mode, the Proving not done,
--                          a practice club in hand, at the Registrar
--   /pilot qualities       (QA5) one of your class's weapons in each quality into the backpack, with their look texts
--   /pilot qroll fine|poor|average|masterwork   (QA5) your next kill of an ordinary (or, for masterwork, dangerous)
--                          monster drops that quality through the real loot path
--   /pilot trace on|off    log what every spell you cast did (server log, [SPELLTRACE]); refills you after each
--                          cast and lets you cast Lost Arts, so a test can try every spell
-- Review A6-2: test commands load only on a server started as a test or dev server (SPIRE_DEV=1, which Jay's PC sets in
-- tools/run_server_wsl.sh for the autopilot; or a test boot / load test). A public server leaves SPIRE_DEV unset.
if os.getenv("SPIRE_DEV") ~= "1" and os.getenv("SPIRE_TESTS") ~= "1" and os.getenv("SPIRE_LOADTEST") ~= "1" then
	logger.info("[Spirebound] {} not loaded: this is not a dev or test server", "the /pilot test commands")
	return
end
local pilot = TalkAction("/pilot")

function pilot.onSay(player, words, param)
	local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. player:getAccountId())
	local email = q and Result.getString(q, "email")
	if q then
		Result.free(q)
	end
	if not email or not email:match("^autopilot%d*@localhost$") then -- autopilot2/3: the party Pilots (S4)
		return false -- not a dev account: the words go out as ordinary chat, as if the command did not exist
	end
	local cmd, rest = param:match("^%s*(%a+)%s*(.*)$")
	if cmd == "jump" then
		local x, y, z = rest:match("(%d+)%D+(%d+)%D+(%d+)")
		local to = x and Position(tonumber(x), tonumber(y), tonumber(z))
		if not to or not Tile(to) then
			player:sendCancelMessage("pilot: no such place")
			return true
		end
		player:teleportTo(to)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: jumped")
	elseif cmd == "level" then -- (gear tests) set the test character's level
		local n = tonumber(rest:match("(%d+)"))
		if not n then
			player:sendCancelMessage("pilot: level n")
			return true
		end
		local l = n - 1
		local need = math.floor((50 * l * l * l - 150 * l * l + 400 * l) / 3) -- Tibia: experience for level n
		if need >= player:getExperience() then
			player:addExperience(need - player:getExperience(), false)
		else -- (ability tests raise a tester to 280 and put it back afterwards)
			player:removeExperience(player:getExperience() - need, false)
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: level " .. player:getLevel())
	elseif cmd == "mode" then -- (RV2 pace tests) "/pilot mode normal|hardcore|deathgame": the difficulty, as the Registrar sets it
		local m = ({ normal = Difficulty.NORMAL, hardcore = Difficulty.HARDCORE, deathgame = Difficulty.DEATHGAME })[rest]
		if m then
			player:kv():scoped("spirebound"):remove("difficulty")
			Difficulty.set(player, m)
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: mode " .. tostring(Difficulty.names[Difficulty.get(player)]))
	elseif cmd == "cavebot" then -- (RV2 pace tests) "/pilot cavebot on|off": the server counts the cavebot as on, as the client reports it
		SpireCavebot.setState(player:getGuid(), rest == "on", os.time())
		player:sendTextMessage(MESSAGE_STATUS, "pilot: cavebot " .. (rest == "on" and "on" or "off"))
	elseif cmd == "rare" then -- (RV3) wear the class's Floor 1 rare weapon (the 0.5% drop) in the weapon hand
		local voc = player:getVocation():getBaseId()
		local id = ({ [4] = "f1_vanguard_drop", [3] = "f1_ranger_drop", [1] = "f1_arcanist_drop", [2] = "f1_mystic_drop" })[voc]
		local item = id and SpireGear.equip(player, id)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: rare " .. (item and item:getName() or "none"))
	elseif cmd == "fishlegend" then -- (AD1b) your next catch is the floor's legendary fish
		SpireFishing.forceNext = SpireFishing.forceNext or {}
		SpireFishing.forceNext[player:getId()] = "old_whiskers"
		player:sendTextMessage(MESSAGE_STATUS, "pilot: the next catch is Old Whiskers")
	elseif cmd == "wearaddons" then -- (6.5c) put on the addons this character owns for the outfit it wears (the outfit window's job)
		local o = player:getOutfit()
		local addons = 0
		for bit = 1, 2 do
			if player:hasOutfit(o.lookType, bit) then
				addons = addons + bit
			end
		end
		o.lookAddons = addons
		player:setOutfit(o)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: addons " .. addons .. " on look " .. o.lookType)
	elseif cmd == "gearreset" then -- (gear tests) forget the barracks' weapon, style and trophies; drop Spirebound gear
		local k = player:kv():scoped("spirebound")
		for _, key in ipairs({ "gear_main_1", "style_points", "style_path", "style_final", "style_respec_at", "style_stance" }) do
			k:remove(key)
		end
		for _, t in ipairs(SpireTrophies.LIST) do
			k:remove("trophy_" .. t.id)
		end
		for _, it in ipairs(SpireGear.carried(player)) do
			if SpireGear.defOf(it) then
				it:remove()
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: gear reset")
	elseif cmd == "fightkit" then -- what this character can really cast now, for the autopilot to fight like a player
		-- "pilot fightkit: attack=words/mana/cd/range,...; heal=words/mana/cd,...; skills=words/cd,..."
		-- (Jay, 2026-11-25: the autopilot only swung its weapon, so kill speed and mana use were never measured)
		local base, lvl = player:getVocation():getBaseId(), player:getLevel()
		-- (party playtests, 2026-11-26) also: heals for party members, taunts and party buffs, the food spell, and the
		-- style abilities this character has really earned
		local atk, heal, skills, ally, buff, food, shield = {}, {}, {}, {}, {}, {}, {}
		local style = SpireStyle.get(player)
		for _, row in ipairs(SpireSpells.list) do
			local earned = (not row.style or SpireStyle.hasAbility(player, row.style)) and (not row.path or style.path == row.path)
				and (not row.final or style.final == row.final)
			if not row.lostArt and earned and SpireSpells.allowed(row, base)
					and SpireSpells.levelFor(row, base) <= lvl and (row.mana or 0) <= player:getMaxMana() then
				if row.kind == "heal_target" or row.kind == "hot_target" or row.kind == "heal_chain" then
					table.insert(ally, string.format("%s/%d/%d/target", row.words, row.mana or 0, row.cd or 1))
				elseif row.kind == "heal_party" or row.kind == "heal_zone" then
					table.insert(ally, string.format("%s/%d/%d/party", row.words, row.mana or 0, row.cd or 1))
				elseif row.kind == "taunt" or row.kind == "party_buff" or row.kind == "dr_party" or row.kind == "dr_self" then
					table.insert(buff, string.format("%s/%d/%d/%s/%d", row.words, row.mana or 0, row.cd or 1, row.kind, row.duration or 0))
				elseif row.kind == "food" then
					table.insert(food, string.format("%s/%d/%d", row.words, row.mana or 0, row.cd or 1))
				elseif row.kind == "manashield" then
					-- (FW4 rerun, 2026-12-22) the casters' mana shield: the raid Pilots never cast it, as the line
					-- did not name it (only the night testers, which read their spell list, did)
					table.insert(shield, string.format("%s/%d/%d/%d", row.words, row.mana or 0, row.cd or 1, row.duration or 0))
				end
				if row.kind == "attack_target" or row.kind == "attack_area" or row.kind == "strike" then
					-- (P0-23, 2026-11-26) beams and waves reach along a line: give their length and a /d mark, so the
					-- autopilot aims them from range instead of only next to the target
					local reach = SpireSpells.DIRECTIONAL and SpireSpells.DIRECTIONAL[row.area]
					table.insert(atk, string.format("%s/%d/%d/%d%s", row.words, row.mana or 0, row.cd or 2,
						row.kind == "attack_target" and (row.range or 4) or (reach or 1), reach and "/d" or ""))
				elseif row.kind == "heal_self" or row.kind == "heal" or row.kind == "heal_burst" then
					table.insert(heal, string.format("%s/%d/%d", row.words, row.mana or 0, row.cd or 1))
				end
			end
		end
		-- (skills= stays in the line, empty: sword skills are shelved, legacy/sword_skills)
		player:sendTextMessage(MESSAGE_STATUS, "pilot fightkit: attack=" .. table.concat(atk, ",") .. "; heal="
			.. table.concat(heal, ",") .. "; skills=" .. table.concat(skills, ",") .. "; ally=" .. table.concat(ally, ",")
			.. "; buff=" .. table.concat(buff, ",") .. "; food=" .. table.concat(food, ",") .. "; shield=" .. table.concat(shield, ","))
	elseif cmd == "heal" then
		player:addHealth(player:getMaxHealth())
		player:addMana(player:getMaxMana())
		player:sendTextMessage(MESSAGE_STATUS, "pilot: healed")
	elseif cmd == "spawn" then
		local name, n, hp = rest:match("^([^,]+),%s*(%d+),%s*(%d+)")
		n, hp = tonumber(n), tonumber(hp)
		if not name then
			player:sendCancelMessage("pilot: spawn name, count, health")
			return true
		end
		local here = player:getPosition()
		local have = {}
		for _, c in ipairs(Game.getSpectators(here, false, false, 5, 5, 5, 5)) do
			if c:isMonster() and c:getName():lower() == name:lower() then
				table.insert(have, c)
			end
		end
		for _, c in ipairs(have) do
			c:setMaxHealth(hp)
			c:addHealth(hp)
		end
		local made, tries = #have, 0
		while made < n and tries < 60 do
			tries = tries + 1
			local a = math.random() * 2 * math.pi
			local d = 2 + math.random(0, 2)
			local pos = Position(here.x + math.floor(math.cos(a) * d + 0.5), here.y + math.floor(math.sin(a) * d + 0.5), here.z)
			local m = Tile(pos) and Game.createMonster(name, pos, false, false)
			if m then
				m:setMaxHealth(hp)
				m:addHealth(hp)
				made = made + 1
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: " .. made .. " " .. name)
	elseif cmd == "mastery" then -- (style tests, P11) set the style tree to Mastery n of stage 1 (no path chosen)
		local n = math.max(1, math.min(10, tonumber(rest) or 1))
		local k = player:kv():scoped("spirebound")
		k:set("style_points", SpireGearData.STYLE_POINTS[n])
		k:remove("style_path")
		k:remove("style_final")
		k:remove("style_stance")
		player:sendTextMessage(MESSAGE_STATUS, "pilot: mastery " .. n)
	elseif cmd == "path" then -- (style tests, P1b) choose a path and finish it: Mastery 10 of stage 2, its ability learned
		local key = rest:gsub("%s", "")
		local k = player:kv():scoped("spirebound")
		k:set("style_points", SpireGearData.STYLE_POINTS[20])
		k:set("style_path", key)
		k:remove("style_final")
		player:sendTextMessage(MESSAGE_STATUS, "pilot: path " .. key)
	elseif cmd == "final" then -- (style tests, P1c) "/pilot final path final": both choices made, the style finished
		local path, final = rest:match("^(%S+)%s+(%S+)")
		local k = player:kv():scoped("spirebound")
		k:set("style_points", SpireGearData.STYLE_POINTS[30])
		k:set("style_path", path)
		k:set("style_final", final)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: final " .. tostring(final))
	elseif cmd == "kit" then -- (HB) the test kit: a Ranger wears a quiver with 100 arrows in the shield hand
		if player:getVocation():getBaseId() == 3 then
			local worn = player:getSlotItem(CONST_SLOT_RIGHT)
			if worn and worn:getId() ~= SpireQuiver.ID then
				worn:moveTo(player:getSlotItem(CONST_SLOT_BACKPACK) or player:getPosition())
				worn = nil
			end
			if not worn then
				SpireQuiver.give(player, 100)
			elseif worn:isContainer() and worn:getItemCountById(3447) < 50 then
				worn:addItem(3447, 100)
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: kit")
	elseif cmd == "quest" then -- (quest tests) "/pilot quest id state": set a quest's state (-1 new, 1 taken, 2 ready, 3 done);
		-- taking a delivery quest also hands over its item
		local id, st = rest:match("^(%S+)%s+(%-?%d+)")
		local q = id and SpireQuests.get(id)
		if q then
			player:setStorageValue(q.storage, tonumber(st))
			if tonumber(st) == 1 and q.kind == "deliver" and player:getItemCount(q.item) == 0 then
				player:addItem(q.item, 1)
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: quest " .. tostring(id) .. " " .. tostring(st))
	elseif cmd == "gear" then -- (boss tests) "/pilot gear n [floor]": wear the class's weapon and armour of that floor (Floor 1
		-- unless given) at tier n, familiarity full. Floor 2 round 4 (2026-12-08): Pilots on Floor 2 had worn Floor 1's gear.
		local tn, fl = rest:match("(%d+)%s*(%d*)")
		local t = tonumber(tn) or 3
		local floorN = tonumber(fl) or 1
		local voc = player:getVocation():getBaseId()
		local worn = {}
		local family = ({ [4] = "sword", [3] = "bow" })[voc] -- the weapon the fight kit's skills need
		for _, spec in ipairs({ { src = "main", slot = CONST_SLOT_LEFT }, { src = "quest", slot = voc == 3 and CONST_SLOT_LEGS or CONST_SLOT_ARMOR } }) do
			local d = spec.src == "main" and family and SpireGear.mainFor(voc, floorN, family) or SpireGear.find(voc, floorN, spec.src)
			if d then
				local old = player:getSlotItem(spec.slot)
				if old then
					old:remove()
				end
				local item = player:addItem(d.base, 1, false, 1, spec.slot)
				if item then
					item:setCustomAttribute("sb_gear", d.id)
					SpireGear.setState(item, { tier = t, famPoints = 10 ^ 6, awakened = false })
					table.insert(worn, d.name)
				end
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: gear tier " .. t .. ": " .. table.concat(worn, ", "))
	elseif cmd == "stairkey" then -- (boss tests) open the Axe-Lord's hall without the three pieces; "/pilot stairkey off" undoes it
		local k = player:kv():scoped("spirebound")
		if rest:find("off") then
			k:remove("stair_key_pilot")
		else
			k:set("stair_key_pilot", os.time())
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: stairkey " .. (k:get("stair_key_pilot") and "on" or "off"))
	elseif cmd == "newbie" then -- (tutorial tests, G2) start over as a character that has just reached the Registrar
		player:setVocation(Vocation(0))
		player:kv():scoped("spirebound"):remove("difficulty")
		player:kv():scoped("spirebound-proving"):remove("done")
		player:kv():scoped("spirebound-notices"):remove("spellbar")
		player:setStorageValue(50121, -1) -- Pell's First Blood can be taken again (G3 test)
		player:setStorageValue(50122, -1)
		player:kv():scoped("quest-tracker"):remove("known-quests") -- the tracker adds Pell's quest again as if new
		player:kv():scoped("quest-tracker"):remove("tracked-missions")
		for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT }) do
			local it = player:getSlotItem(slot)
			if it then
				it:remove()
			end
		end
		player:addItem(3270, 1, true, 1, CONST_SLOT_LEFT)
		if Town(50) then
			player:setTown(Town(50))
		end
		local r = WorldPoints.tutorial_registrar
		if r then
			player:teleportTo(Position(r.x - 2, r.y, r.z))
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: newbie")
	elseif cmd == "clear" then
		local n = 0
		for _, c in ipairs(Game.getSpectators(player:getPosition(), false, false, 9, 9, 9, 9)) do
			if c:isMonster() then
				c:remove()
				n = n + 1
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: cleared " .. n)
	elseif cmd == "qualities" then -- (QA5) one weapon of each quality, and what a look at each says
		local d = SpireGear.mainOfClass(player:getVocation():getBaseId(), 1, 0)
		for _, q in ipairs(SpireGearData.QUALITY_ORDER) do
			local item = d and SpireGear.make(player, d.id, q)
			if item then
				player:sendTextMessage(MESSAGE_LOOK, "You see " .. item:getName() .. ". " .. (item:getAttribute(ITEM_ATTRIBUTE_DESCRIPTION) or ""))
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: four qualities given")
	elseif cmd == "qroll" then -- (QA5) fix the dice for the next kill
		local rolls = { poor = { chance = 0, quality = 0, class = 0 }, average = { chance = 0, quality = 0.99, class = 0 },
			fine = { chance = 0, quality = 0, class = 0 }, masterwork = { mw = 0, other = 0.999 } }
		SpireGear.testRolls[player:getId()] = rolls[rest] or rolls.fine
		player:sendTextMessage(MESSAGE_STATUS, "pilot: next kill drops " .. (rolls[rest] and rest or "fine"))
	elseif cmd == "mount" then -- (mount art checks) "/pilot mount [id]": that mount (1, the Dun Fell Pony) for this test account, and up on it
		local id = tonumber(rest) or 1
		if not SpireMounts or not SpireMounts.byId(id) then
			player:sendCancelMessage("pilot: no such mount")
			return true
		end
		SpireMounts.grant(player, id)
		local o = player:getOutfit() -- and up on it, through the game's own outfit path (the riding rules still decide)
		o.lookMount = SpireMounts.byId(id).look
		player:setOutfit(o)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: mount " .. id .. " given, look " .. SpireMounts.byId(id).look)
	elseif cmd == "look" then -- (HL17 riding checks) "/pilot look n": wear class look n (2001 to 2008), on foot
		local n = tonumber(rest) or 0
		if n < 2001 or n > 2008 then
			player:sendCancelMessage("pilot: look 2001 to 2008")
			return true
		end
		local o = player:getOutfit()
		o.lookType, o.lookMount, o.lookAddons = n, 0, 0
		player:setOutfit(o)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: look " .. n)
	elseif cmd == "camp" then -- (FU3 client run) "/pilot camp open [target]": the Stair Camp acts as if the Axe-Lord still
		-- stood, its bar emptied and its target small (60); the floor record itself is untouched. "/pilot camp real" ends it.
		local a, n = rest:match("^(%a*)%s*(%d*)")
		if a == "open" then
			SpireCamp.testRec = {}
			SpireCamp.reset()
			local s = SpireCamp.state()
			s.target = tonumber(n) or 60
			SpireCamp.save(s)
		else
			SpireCamp.testRec = nil
			SpireCamp.reset()
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: camp " .. (SpireCamp.isOpen() and "open" or "closed"))
	elseif cmd == "manor" then -- (HB19b client look) "/pilot manor own <body colour>": this character owns Spire Manor and
		-- wears that body colour (88 blue, 82 green, 0 white, 94 red), and the banners are hung again; "/pilot manor clear"
		-- leaves the manor with no owner and the banners as they hang for nobody
		local a, n = rest:match("^(%a*)%s*(%d*)")
		local house = SpireManor.house()
		if house and a == "own" then
			house:setHouseOwner(player:getGuid())
			local o = player:getOutfit()
			o.lookBody = tonumber(n) or 88
			player:setOutfit(o)
		elseif house then
			house:setHouseOwner(0)
		end
		local ok, hung, colour = pcall(SpireManor.hangBanners)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: manor " .. tostring(a) .. ", banners " .. tostring(colour or SpireManor.bannerNow))
	elseif cmd == "hound" then -- (RW2 client look) "/pilot hound prep" (each member: a forced lucky roll, beside the Gate
		-- Hound), "/pilot hound kill" (the leader: the party's equal shares kill the real Gate Hound); the same steps as the
		-- test copy's /rv rwhound (dev_review.lua), for Pilot characters in a real client
		if SpireRw2 and SpireRw2.hound then
			SpireRw2.hound(player, rest)
			player:sendTextMessage(MESSAGE_STATUS, "pilot: hound " .. rest)
		else
			player:sendCancelMessage("pilot: the review commands are not loaded here")
		end
	elseif cmd == "give" then
		local id, n = rest:match("(%d+)%D+(%d+)")
		local before = player:getItemCount(tonumber(id))
		player:addItem(tonumber(id), tonumber(n))
		local got = player:getItemCount(tonumber(id)) - before
		player:sendTextMessage(MESSAGE_STATUS, got > 0 and ("pilot: given " .. got) or "pilot: no room, it fell on the floor")
	elseif cmd == "roamer" then -- (AD4 tests) "/pilot roamer frenzied boar [pity]": bring a rare roamer out at a real spot of
		-- its grounds (as the timer does) and say where; "pity" fills this character's keepsake counter, so the kill drops it
		local name = rest:gsub("%s*pity%s*$", "")
		local r = SpireRoamers.get(name)
		if r and rest:match("pity%s*$") then
			player:kv():scoped("spirebound-roamers"):set("since_" .. r.id, 100)
		end
		local m, why = SpireRoamers.spawn(name)
		player:sendTextMessage(MESSAGE_STATUS, m and ("pilot: roamer " .. m:getName() .. " at " .. m:getPosition():toString()) or ("pilot: roamer " .. tostring(why)))
	elseif cmd == "playtime" then -- (RV6 tests) "/pilot playtime n": count as having played n seconds (2-hour shield)
		SpirePvP.setPlayTime(player, tonumber(rest) or 0)
		player:sendTextMessage(MESSAGE_STATUS, "Play time set to " .. SpirePvP.playSeconds(player) .. " seconds.")
	elseif cmd == "pvphit" then -- (M5 tests) start the player-fight lock as if another player had hit you
		SpirePvPLock.mark(player, os.time())
		player:sendTextMessage(MESSAGE_STATUS, "pilot: player fight for " .. SpirePvPLock.LOCK .. " seconds")
	elseif cmd == "emptybag" then -- (M1 tests) the test character's backpack, emptied (loot from earlier runs fills it)
		local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
		local n = 0
		if bag and bag:isContainer() then
			for i = bag:getSize() - 1, 0, -1 do
				local it = bag:getItem(i)
				if it then
					it:remove()
					n = n + 1
				end
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: emptied " .. n)
	elseif cmd == "beacon" then -- (M1 tests) "/pilot beacon n": put out every fire of floor n's Beacon
		local n = tonumber(rest:match("(%d+)")) or 1
		SpireBeacons.put(n, { slots = {} })
		SpireBeacons.syncBowls(n, os.time())
		player:sendTextMessage(MESSAGE_STATUS, "pilot: beacon " .. n .. " dark")
	elseif cmd == "bosshp" then -- (boss tests) "/pilot bosshp n": a boss within 9 tiles drops to n% health; the kill stays real
		local pct = math.max(1, math.min(100, tonumber(rest:match("%d+")) or 10))
		local n = 0
		for _, c in ipairs(Game.getSpectators(player:getPosition(), false, false, 9, 9, 9, 9)) do
			if c:isMonster() and ((SpireBoss and SpireBoss.defs[c:getName()]) or (SpireRoamers and SpireRoamers.byName(c:getName())) or (SpireTrophies and SpireTrophies.byBoss(c:getName()))) then
				c:addHealth(math.floor(c:getMaxHealth() * pct / 100) - c:getHealth())
				n = n + 1
			end
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: bosshp " .. pct .. "% on " .. n .. " boss(es)")
	elseif cmd == "openfloor" then -- (walk tests on a fresh test database) "/pilot openfloor": Floor 1's guardian counts as
		-- fallen, so Floor 2 is open, as the loadbots' own commands do; /rv floorsreset undoes it
		if not Floors.get(1).bossDeadAt then
			Floors.recordClear(1, { "Loadbot" }, nil, 0)
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: floor 2 " .. (Floors.isOpen(2) and "open" or "still sealed"))
	elseif cmd == "bossdmg" then -- (boss tests) "/pilot bossdmg start" marks a boss within 9 tiles; "/pilot bossdmg" says how much
		-- health it has lost since, per minute (the Floor 2 round 4 measure of what a party really deals: herd shield included)
		SpirePilotBossDmg = SpirePilotBossDmg or {}
		local said = 0
		for _, c in ipairs(Game.getSpectators(player:getPosition(), false, false, 9, 9, 9, 9)) do
			if c:isMonster() and SpireBoss and SpireBoss.defs[c:getName()] then
				local id = c:getId()
				if rest:find("start") or not SpirePilotBossDmg[id] then
					SpirePilotBossDmg[id] = { hp = c:getHealth(), t = os.time() }
					player:sendTextMessage(MESSAGE_STATUS, "pilot: bossdmg start on " .. c:getName() .. " at " .. c:getHealth())
				else
					local m = SpirePilotBossDmg[id]
					local lost, secs = m.hp - c:getHealth(), math.max(1, os.time() - m.t)
					player:sendTextMessage(MESSAGE_STATUS, string.format("pilot: bossdmg %s lost %d in %d s = %d a minute (%d%% left)",
						c:getName(), lost, secs, math.floor(lost * 60 / secs), math.floor(100 * c:getHealth() / c:getMaxHealth())))
					logger.info("[pilot] bossdmg {} lost {} in {} s", c:getName(), lost, secs)
				end
				said = said + 1
			end
		end
		if said == 0 then
			player:sendTextMessage(MESSAGE_STATUS, "pilot: bossdmg: no boss within 9 tiles")
		end
	elseif cmd == "fx" then -- (effect films) "/pilot fx id [tiles] [seconds] [ms]": play effect id on a block of tiles east of you,
		-- again every ms, for the seconds given, so a ground mark can be judged on twenty tiles at once
		local id, n, secs, ms = rest:match("(%d+)%s*(%d*)%s*(%d*)%s*(%d*)")
		id, n, secs, ms = tonumber(id), tonumber(n) or 20, tonumber(secs) or 4, tonumber(ms) or 1000
		if not id then
			player:sendTextMessage(MESSAGE_STATUS, "pilot: fx: which effect?")
			return true
		end
		local at = player:getPosition()
		local function play(left)
			for i = 0, n - 1 do
				Position(at.x + 1 + i % 5, at.y - 2 + math.floor(i / 5), at.z):sendMagicEffect(id)
			end
			if left > 1 then
				addEvent(play, ms, left - 1)
			end
		end
		play(math.max(1, math.floor(secs * 1000 / ms)))
		player:sendTextMessage(MESSAGE_STATUS, "pilot: fx " .. id .. " on " .. n .. " tiles")
	elseif cmd == "fin" then -- (shop films, SH5) "/pilot fin a b c d [land]": the nearest monster within 4 tiles is killed, and the four
		-- 64-pixel pieces of one 96-pixel finisher play in the same instant on its tile and the tiles east, south and
		-- south-east of it (an effect is anchored by its bottom-right tile, so a larger picture is sent as tile pieces)
		local a, b, c, d, land = rest:match("(%d+)%s+(%d+)%s+(%d+)%s+(%d+)%s*(%d*)") -- land: ms until the picture strikes (the fall waits for it: finisher.lua)
		local here, best, bd = player:getPosition(), nil, nil
		for _, m in ipairs(Game.getSpectators(here, false, false, 4, 4, 4, 4)) do
			if m:isMonster() then
				local dist = m:getPosition():getDistance(here)
				if not bd or dist < bd then
					best, bd = m, dist
				end
			end
		end
		if not (a and best) then
			player:sendTextMessage(MESSAGE_STATUS, "pilot: fin a b c d (and a monster within 4 tiles)")
			return true
		end
		-- For a clear film the monster is first stood two tiles east of you on swept ground (old corpses and pools
		-- from earlier takes removed), and dies a moment later where it then stands.
		local stand = Position(here.x + 2, here.y, here.z)
		for dx = -2, 2 do
			for dy = -2, 2 do
				local t = Tile(Position(stand.x + dx, stand.y + dy, stand.z))
				for _, item in ipairs(t and t:getItems() or {}) do
					pcall(function()
						local it = item:getType()
						if it:isCorpse() or it:isMovable() or it:getDecayTime() > 0 then
							item:remove()
						end
					end)
				end
			end
		end
		best:teleportTo(stand)
		local mid, name, pid = best:getId(), best:getName(), player:getId()
		addEvent(function()
			local m = Monster(mid)
			if not m then
				return
			end
			local pl = Player(pid)
			if not pl then
				return
			end
			pcall(function()
				m:setHealth(40) -- so the last hit shows a small number, not the test monster's 200,000
			end)
			-- the real finisher: your blow is held back, the picture plays, the monster falls as it strikes
			SpireFinisher.wear(pl, nil, { pieces = { tonumber(a), tonumber(b), tonumber(c), tonumber(d) }, land = tonumber(land) or 500 })
			SpireFinisher.arm(pl, m)
			doTargetCombatHealth(pl, m, COMBAT_PHYSICALDAMAGE, -4000, -4000, CONST_ME_NONE, ORIGIN_NONE)
		end, 700)
		player:sendTextMessage(MESSAGE_STATUS, "pilot: fin on " .. name)
	elseif cmd == "aura" then -- (shop films, SH5) "/pilot aura id [seconds] [ms]": effect id on your own tile now and again every
		-- ms (its loop's length), wherever you stand by then. A plain effect stays on the tile it was sent to: a real aura
		-- that follows a walking player needs the client's attached effects, which nothing uses yet.
		local id, secs, ms = rest:match("(%d+)%s*(%d*)%s*(%d*)")
		id, secs, ms = tonumber(id), tonumber(secs) or 8, tonumber(ms) or 1760
		if not id then
			player:sendTextMessage(MESSAGE_STATUS, "pilot: aura: which effect?")
			return true
		end
		local pid = player:getId()
		local function play(left)
			local p = Player(pid)
			if not p then
				return
			end
			p:getPosition():sendMagicEffect(id)
			if left > 1 then
				addEvent(play, ms, left - 1)
			end
		end
		play(math.max(1, math.floor(secs * 1000 / ms)))
		player:sendTextMessage(MESSAGE_STATUS, "pilot: aura " .. id)
	elseif cmd == "wear" then -- (SH4) "/pilot wear id" or "/pilot wear off": a look attached to you, so it walks with you
		-- (the client's list is client/modules/game_spirelooks); every client near you is told
		local worn = {}
		for _, id in ipairs(player:getAttachedEffects() or {}) do
			worn[#worn + 1] = id
		end
		for _, id in ipairs(worn) do
			player:detachEffectById(id)
		end
		local id = tonumber(rest:match("%d+"))
		if id then
			player:attachEffectById(id, true)
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: wear " .. (id or "off"))
	elseif cmd == "strike" then -- (weapon strike films, PL19) "/pilot strike missile hit [times] [monster]": a monster stands four
		-- tiles east and does not walk; you face it and that missile flies to it every two seconds (a normal attack's
		-- pace), with that hit effect where it lands. Shows a weapon's strike before any weapon is wired to it.
		local mis, hit, times, name = rest:match("(%d+)%s+(%d+)%s*(%d*)%s*(.*)")
		mis, hit, times = tonumber(mis), tonumber(hit), tonumber(times) or 3
		if not mis then
			player:sendTextMessage(MESSAGE_STATUS, "pilot: strike missile hit [times] [monster]")
			return true
		end
		local here = player:getPosition()
		local there = Position(here.x + 4, here.y, here.z)
		local m = Tile(there) and Tile(there):getTopCreature() -- the one an earlier "/pilot strike 0 0 0" stood there stays
		m = not m and Game.createMonster(name ~= "" and name or "Field Rat", there, false, true)
		if m then
			m:setMaxHealth(200000)
			m:addHealth(200000)
			m:changeSpeed(-m:getSpeed())
		end
		player:setDirection(DIRECTION_EAST)
		local function shoot(left)
			here:sendDistanceEffect(there, mis)
			if hit > 0 then
				there:sendMagicEffect(hit)
			end
			if left > 1 then
				addEvent(shoot, 2000, left - 1)
			end
		end
		if times > 0 then -- times 0: only the standing monster, for filming a spell's flight
			addEvent(shoot, 600, times)
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: strike " .. mis .. " " .. hit)
	elseif cmd == "hp" then
		-- (PvP tests) set your health, to test what saves you from a killing blow
		local n = tonumber(rest:match("(%d+)")) or player:getMaxHealth()
		player:addHealth(n - player:getHealth())
		player:sendTextMessage(MESSAGE_STATUS, "pilot: health " .. player:getHealth())
	elseif cmd == "pardon" then
		-- (PvP tests) forget skulls and unjust kills from the test fights
		player:setSkull(SKULL_NONE)
		player:setSkullTime(0)
		SpirePvP.scope(player):remove("frags")
		player:sendTextMessage(MESSAGE_STATUS, "pilot: pardoned")
	elseif cmd == "arena" then
		-- (PvP tests) a Wild PvP arena event with just the test characters: "join", then "go" from the last one in
		local what = rest:match("(%a+)")
		if what == "join" then
			if not SpireArena.current then
				SpireArena.current = SpireArena.new("wild", os.time())
			end
			local ok, why = SpireArena.join(SpireArena.current, player:getGuid(), player:getName(), player:getLevel())
			player:sendTextMessage(MESSAGE_STATUS, "pilot: arena " .. (ok and "joined" or tostring(why)))
		elseif what == "go" and SpireArena.current then
			local keep = SpireArena.MIN_PLAYERS
			SpireArena.MIN_PLAYERS = 2
			SpireArena.begin()
			SpireArena.MIN_PLAYERS = keep
			player:sendTextMessage(MESSAGE_STATUS, "pilot: arena " .. tostring(SpireArena.current and SpireArena.current.phase))
		elseif what == "solo" and not SpireArena.current then
			-- (M4 tests) the real event loop with one test character and an absent dummy: stand still and watch the
			-- pressure rise, the idle move at 60 seconds and the deserter at 2 minutes
			local st = SpireArena.new("lms", os.time())
			SpireArena.current = st
			SpireArena.join(st, player:getGuid(), player:getName(), math.max(player:getLevel(), SpireArena.MIN_LEVEL))
			SpireArena.join(st, -1, "Arena Dummy", SpireArena.MIN_LEVEL)
			st.players[-1].dummy = true
			local keep = SpireArena.MIN_PLAYERS
			SpireArena.MIN_PLAYERS = 2
			SpireArena.begin()
			SpireArena.MIN_PLAYERS = keep
			player:sendTextMessage(MESSAGE_STATUS, "pilot: arena solo " .. tostring(SpireArena.current and SpireArena.current.phase))
		elseif what == "open" and not SpireArena.current then -- (M4 tests) sign-ups open, no broadcast, no timer
			SpireArena.current = SpireArena.new("lms", os.time())
			player:sendTextMessage(MESSAGE_STATUS, "pilot: arena open")
		elseif what == "unban" then -- (M4 tests) lift a deserter ban
			player:kv():scoped("spirebound-arena"):remove("banUntil")
			player:sendTextMessage(MESSAGE_STATUS, "pilot: arena unbanned")
		elseif what == "stop" and SpireArena.current then
			if SpireArena.current.phase == "running" then
				SpireArena.finish(SpireArena.current, {})
			else
				SpireArena.current = nil
			end
			player:sendTextMessage(MESSAGE_STATUS, "pilot: arena stopped")
		end
	elseif cmd == "wall" then
		-- (PvP spell tests) put a wall item (vine 2130, barrier 2128) this many tiles ahead of you
		local id, n = rest:match("(%d+)%D+(%d+)")
		local pos = player:getPosition()
		for _ = 1, tonumber(n) do
			pos:getNextPosition(player:getDirection())
		end
		local it = Game.createItem(tonumber(id), 1, pos)
		if it then
			it:decay()
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: wall " .. (it and "placed" or "failed"))
	elseif cmd == "notice" then
		-- (H0b) "/pilot notice on|off": every second, write each wild monster in view to the server log
		-- (distance, clear line of sight, whether it is after you); "/pilot notice ghost" also makes you invisible,
		-- so monsters ignore you and wander as if nobody were there
		local pid = player:getId()
		SpirePilotNotice = SpirePilotNotice or {}
		if rest:find("ghost") then
			local c = Condition(CONDITION_INVISIBLE)
			c:setParameter(CONDITION_PARAM_TICKS, 15 * 60 * 1000)
			player:addCondition(c)
		elseif rest:find("off") then
			player:removeCondition(CONDITION_INVISIBLE)
			SpirePilotNotice[pid] = nil
			player:sendTextMessage(MESSAGE_STATUS, "pilot: notice off")
			return true
		end
		if not SpirePilotNotice[pid] then
			SpirePilotNotice[pid] = true
			local function tick()
				local p = Player(pid)
				if not p or not SpirePilotNotice[pid] then
					SpirePilotNotice[pid] = nil
					return
				end
				local here = p:getPosition()
				for _, c in ipairs(Game.getSpectators(here, false, false, 9, 9, 7, 7)) do
					if c:isMonster() and not c:getMaster() then
						local cp = c:getPosition()
						local t = c:getTarget()
						logger.info(string.format("NOTICE %d %s %d %d %d %d %d %d %d", os.time(), c:getName(), c:getId(),
							cp.x, cp.y, here.x, here.y, here:isSightClear(cp) and 1 or 0, (t and t:getId() == pid) and 1 or 0))
					end
				end
				addEvent(tick, 1000)
			end
			tick()
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: notice on")
	elseif cmd == "unsummon" then
		for _, m in ipairs(player:getSummons()) do
			m:remove()
		end
		player:sendTextMessage(MESSAGE_STATUS, "pilot: summons gone")
	elseif cmd == "logout" then
		-- end of a test: leave at once, summons and all, so the next tester on this account can log in
		for _, m in ipairs(player:getSummons()) do
			m:remove()
		end
		SpireSpells.TRACE[player:getId()] = nil
		player:remove()
		return true
	elseif cmd == "trace" then
		SpireSpells.TRACE[player:getId()] = rest:find("on") and true or nil
		player:sendTextMessage(MESSAGE_STATUS, "pilot: trace " .. (SpireSpells.TRACE[player:getId()] and "on" or "off"))
	else
		player:sendCancelMessage("pilot: jump x, y, z | heal | spawn name, n, hp | clear | give id, n | trace on|off")
	end
	return true -- handled: the client showed "/pilot ..." as normal chat when this returned false
end

pilot:separator(" ")
pilot:groupType("normal")
pilot:register()

-- (the raid session's Axe-Lord fights, 2026-12-22) a boss's warning marks (SpireBoss.markTiles: red smoke, the blow a
-- moment later) are a magic effect, and this client build gives its scripts no way to read an effect on a tile, so the
-- Pilots stood in them (a mark killed the Mystic at 61%). A player sees the smoke; the Pilot is told instead, and only
-- the Pilot: "pilot marks: x,y,z x,y,z in ms" to each Pilot account within sight. The marks, their timing and their
-- damage are the boss's own, unchanged.
local pilotAccount = {}
local function isPilotAccount(player)
	local id = player:getAccountId()
	if pilotAccount[id] == nil then
		local q = db.storeQuery("SELECT `email` FROM `accounts` WHERE `id` = " .. id)
		local email = q and Result.getString(q, "email")
		if q then
			Result.free(q)
		end
		pilotAccount[id] = email and email:match("^autopilot%d*@localhost$") and true or false
	end
	return pilotAccount[id]
end
-- (2026-12-23) every boss warning goes through SpireBoss.telegraph, which calls this: danger tiles as "pilot marks: ..."
-- (the autopilot already steps off them), safe tiles as "pilot safe: x,y,z ... in ms" (stand on one until it lands)
if SpireBoss then
	SpireBoss.pilotNotify = function(kind, tiles, ms)
		if not tiles or not tiles[1] then
			return
		end
		local parts = {}
		for _, p in ipairs(tiles) do
			parts[#parts + 1] = string.format("%d,%d,%d", p.x, p.y, p.z)
		end
		local text
		if kind == "safe" then
			text = "pilot safe: " .. table.concat(parts, " ") .. " in " .. math.floor(ms)
		else
			text = "pilot marks: " .. table.concat(parts, " ") .. " in " .. math.floor(ms)
		end
		for _, c in ipairs(Game.getSpectators(tiles[1], false, true, 9, 9, 7, 7)) do
			if isPilotAccount(c) then
				c:sendTextMessage(MESSAGE_STATUS, text)
			end
		end
	end
end
