-- Gear in the game: rare alternative weapons from each floor's harder monsters (gear progression spec 4.5).
-- Rules: lib/spirebound/gear.lua. Data: lib/spirebound/gear_data.lua (tools/gen_gear.py).

-- ---------------------------------------------------------------- weapon qualities in the loot (QA5)
-- Rolls for one character's next kill can be fixed by the test server (scripts/spirebound/dev_quality.lua):
-- SpireGear.testRolls[player id] = { chance = 0, quality = 0.9, class = 0, family = 0, mw = 0.999, other = 0.999 }
SpireGear.testRolls = SpireGear.testRolls or {}
SpireCleanup.add(function(pid) SpireGear.testRolls[pid] = nil end)

function SpireGear.roll(player, what)
	local t = player and SpireGear.testRolls[player:getId()]
	if t and t[what] ~= nil then
		return t[what]
	end
	return math.random()
end

-- The Arbiter's ledger (and its tripwire for a flood of Masterwork weapons)
function SpireGear.noteQuality(player, quality, name)
	if SpireArbiter and SpireArbiter.noteContent then
		SpireArbiter.noteContent(os.time(), "weapon_" .. (quality or "average"), "")
	end
	if quality == "masterwork" and SpireArbiter and SpireArbiter.noteMasterwork then
		SpireArbiter.noteMasterwork(player, name)
	end
	logger.info("[Spirebound] quality weapon {} for {}", name, player:getName())
end

-- Tell the finder (coloured for Fine and Masterwork) and, for Masterwork, the party
function SpireGear.qualityLoot(player, item, quality, from, inCorpse)
	local name = item:getName()
	local where = inCorpse and "lies in the remains" or "is yours (it went into your backpack)"
	if quality == "masterwork" then
		player:getPosition():sendMagicEffect(CONST_ME_FIREWORK_YELLOW or CONST_ME_GIFT_WRAPS)
		player:sendTextMessage(MESSAGE_LOOT, string.format("Masterwork! A %s %s, from the %s.", name, where, from))
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Masterwork! %s, from the %s.", name, from))
		local party = player:getParty()
		if party then
			local members = party:getMembers() or {}
			table.insert(members, party:getLeader())
			for _, m in ipairs(members) do
				if m and m:getId() ~= player:getId() then
					m:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("%s found a Masterwork weapon: %s!", player:getName(), name))
				end
			end
		end
	elseif quality == "fine" then
		player:sendTextMessage(MESSAGE_LOOT, string.format("A %s %s!", name, where))
	else
		player:sendTextMessage(MESSAGE_STATUS, string.format("A %s %s.", name, where))
	end
	SpireGear.noteQuality(player, quality, name)
end

-- One kill: an ordinary monster may leave a Poor, Average or Fine weapon in the corpse; a dangerous one rolls the
-- Masterwork hunt for everyone who fought it (each with their own count: the limit on bad luck).
function SpireGear.qualityDrops(monster, corpse, owner)
	local name = monster:getName()
	if not (SpireCavebot and SpireCavebot.blocksRewards(owner)) then
		local q = SpireGear.ordinaryQuality(name, { chance = SpireGear.roll(owner, "chance"), quality = SpireGear.roll(owner, "quality") })
		if q then
			local d = SpireGear.mainOfClass(SpireGear.dropClass(owner:getVocation():getBaseId(), SpireGear.roll(owner, "class")), 1, SpireGear.roll(owner, "family"))
			local item = d and SpireGear.make(corpse, d.id, q)
			if item then
				if q == "fine" then
					corpse:getPosition():sendMagicEffect(CONST_ME_GIFT_WRAPS)
				end
				SpireGear.qualityLoot(owner, item, q, name, true)
			end
		end
	end
	local extra = (SpireTrophies and SpireTrophies.byBoss and SpireTrophies.byBoss(name) ~= nil)
		or (SpireArbiter and SpireArbiter.ones and SpireArbiter.ones[monster:getId()] ~= nil)
	if not extra and not SpireGearData.masterworkFrom[name] then
		SpireGear.testRolls[owner:getId()] = nil
		return
	end
	local fighters = SpireFinds and SpireFinds.creditList(monster) or {}
	if #fighters == 0 then
		fighters = { owner }
	end
	for _, p in ipairs(fighters) do
		if SpireGear.isDangerous(name, p:getLevel(), extra) and not (SpireCavebot and SpireCavebot.blocksRewards(p)) then
			SpireGear.masterworkRoll(p, name)
		end
	end
	SpireGear.testRolls[owner:getId()] = nil
end

-- The Masterwork hunt for one fighter: own class with a chance that grows to certain at the cap, and a small flat
-- chance of one for another class (to trade). The count is hidden: kv "mw_count".
function SpireGear.masterworkRoll(p, from)
	local k = p:kv():scoped("spirebound")
	local count = (k:get("mw_count") or 0) + 1
	local own = p:getVocation():getBaseId()
	local given = {}
	if SpireGear.roll(p, "mw") < SpireGear.masterworkChance(count) then
		local d = SpireGear.mainOfClass(own, 1, SpireGear.roll(p, "family"))
		local item = d and SpireGear.make(p, d.id, "masterwork")
		if item then
			table.insert(given, item)
			count = 0
		end
	end
	if SpireGear.roll(p, "other") < SpireGearData.MASTERWORK_BASE then
		local d = SpireGear.mainOfClass(SpireGear.dropClass(own, 0.999 - SpireGear.roll(p, "class") * 0.4999), 1, SpireGear.roll(p, "family"))
		local item = d and SpireGear.make(p, d.id, "masterwork")
		if item then
			table.insert(given, item)
		end
	end
	k:set("mw_count", count)
	for _, item in ipairs(given) do
		SpireGear.qualityLoot(p, item, "masterwork", from, false)
	end
	if p:getId() ~= nil and SpireGear.testRolls[p:getId()] then
		SpireGear.testRolls[p:getId()] = nil
	end
	return #given
end

-- AR2: a ladder piece a monster dropped (its loot table, tools/gen_gear.py LADDER_LOOT) gets its quality when it lands
-- in the corpse, after every other loot callback has run. An Average one stays a plain Tibia item.
local ladderDrops = EventCallback("SpireGearLadderQuality")
function ladderDrops.monsterPostDropLoot(monster, corpse)
	if not corpse or not corpse:isContainer() or monster:getMaster() then
		return
	end
	local owner = Player(corpse:getCorpseOwner())
	local forced = owner and SpireGear.testDrop and SpireGear.testDrop[owner:getId()]
	if forced then -- (tests only: dev_review.lua "/rv arfind" makes this kill drop the piece under test)
		SpireGear.testDrop[owner:getId()] = nil
		corpse:addItem(forced, 1)
	end
	local name = monster:getName()
	local hard = (SpireGearData.ladderHard or {})[name] or SpireGearData.qualityMonsters[name] == "hard" or SpireGearData.masterworkFrom[name] ~= nil
		or (SpireFinds and SpireFinds.isElite(name)) or false
	for i = corpse:getSize() - 1, 0, -1 do
		local item = corpse:getItem(i)
		if item and SpireGear.byItem[item:getId()] and not item:getCustomAttribute("sb_gear") and not item:hasAttribute(ITEM_ATTRIBUTE_NAME) then
			local q = SpireGear.ladderQuality(hard, SpireGear.forceLadder and SpireGear.forceLadder[owner and owner:getId() or 0] or math.random())
			if q ~= "average" then
				SpireGear.setState(item, { quality = q })
				if q == "fine" and owner then
					corpse:getPosition():sendMagicEffect(CONST_ME_GIFT_WRAPS)
					owner:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A Fine piece lies in the remains: " .. item:getName() .. "!")
				end
			end
		end
	end
	if owner and SpireGear.forceLadder then
		SpireGear.forceLadder[owner:getId()] = nil
	end
end
ladderDrops:register()

local drops = EventCallback("SpireGearDrops")
function drops.monsterOnDropLoot(monster, corpse)
	local owner = Player(corpse:getCorpseOwner())
	if not owner or not corpse:isContainer() then
		return
	end
	local shards = SpireGearData.shardMonsters[monster:getName()]
	if shards and not monster:getMaster() then -- Hearth Shards (spec 4.4)
		local kv = owner:kv():scoped("spirebound")
		for grade in pairs(shards) do
			local key = "shard_since_" .. grade
			local since = kv:get(key) or 0
			local chance = type(shards[grade]) == "number" and shards[grade] or SpireGearData.SHARD_CHANCE[grade]   -- the Ram's own rate
			if SpireGear.shardRoll(chance, since, math.random()) then
				corpse:addItem(SpireGearData.tokens[1][grade], 1)
				kv:set(key, 0)
				-- the rare-drop moment (F1-42): a sparkle on the corpse and a line of its own
				corpse:getPosition():sendMagicEffect(CONST_ME_GIFT_WRAPS)
				owner:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("A %s glints in the remains!", SpireGearData.tokenNames[SpireGearData.tokens[1][grade]][1]))
			else
				kv:set(key, since + 1)
			end
		end
	end
	-- a rare weapon (review B4-2: elites and the Ram only, the looter's own class twice as likely)
	local d = not monster:getMaster() and SpireGear.rareDrop(monster:getName(), owner:getVocation():getBaseId(), math.random(), math.random())
	if SpireGear.forceRare and SpireGear.forceRare[owner:getId()] and SpireFinds and SpireFinds.isElite(monster:getName()) then
		SpireGear.forceRare[owner:getId()] = nil -- (tests only: scripts/spirebound/dev_adventure.lua "/adv rare on")
		local cls = ({ "arcanist", "mystic", "ranger", "vanguard" })[owner:getVocation():getBaseId()]
		d = cls and SpireGear.def("f1_" .. cls .. "_drop") or d
	end
	-- QA5: a rare named weapon always comes Fine or Masterwork (spec 5, Q135 call 5)
	local named = d and SpireGear.make(corpse, d.id, SpireGear.namedQuality(SpireGear.roll(owner, "named")))
	if named then
		corpse:getPosition():sendMagicEffect(CONST_ME_GIFT_WRAPS)
		owner:sendTextMessage(MESSAGE_EVENT_ADVANCE, "A rare weapon lies in the remains: " .. named:getName() .. "!")
		SpireGear.noteQuality(owner, SpireGear.state(named).quality, named:getName())
		if SpireFinds then -- adventure layer 4.2: the whole server hears it
			SpireFinds.announce("rare_weapon", { owner }, { item = named:getName(), from = monster:getName() })
		end
	end
	-- QA5: quality weapons from ordinary monsters, and the Masterwork hunt on dangerous ones
	if not monster:getMaster() then
		SpireGear.qualityDrops(monster, corpse, owner)
	end
	-- adventure layer: elites count on the Discoveries page and for season firsts (everyone who hurt it)
	if SpireFinds and SpireFinds.isElite(monster:getName()) and not monster:getMaster() then
		local credit = SpireFinds.creditList(monster)
		for _, p in ipairs(credit) do
			SpireDiscoveries.mark(p, "elite", monster:getName())
		end
		SpireFinds.first("elite", monster:getName(), credit, monster:getName())
	end
end
drops:register()

-- ---------------------------------------------------------------- Weaponsmith talk: upgrade, reforge, replace
local pending = {} -- player id -> function to run on "yes"
SpireCleanup.add(function(pid) pending[pid] = nil end)
SpireGear.WEAPONSMITH = "Weaponsmith Garrick"

-- AR1: every worn piece takes tiers now; "upgrade helmet", "upgrade legs", "upgrade boots" or "upgrade shield" picks
-- that one, "upgrade armour" the body armour first (then legs, helmet, boots, as before)
SpireGear.ARMOUR_WORDS = { { "helmet", { CONST_SLOT_HEAD } }, { "hat", { CONST_SLOT_HEAD } }, { "legs", { CONST_SLOT_LEGS } },
	{ "boots", { CONST_SLOT_FEET } }, { "shield", { CONST_SLOT_LEFT, CONST_SLOT_RIGHT } }, { "spellbook", { CONST_SLOT_LEFT, CONST_SLOT_RIGHT } } }
local function armourPiece(player, lower)
	local slots = { CONST_SLOT_ARMOR, CONST_SLOT_LEGS, CONST_SLOT_HEAD, CONST_SLOT_FEET }
	for _, w in ipairs(SpireGear.ARMOUR_WORDS) do
		if lower and MsgContains(lower, w[1]) then
			slots = w[2]
			break
		end
	end
	for _, slot in ipairs(slots) do
		local it = player:getSlotItem(slot)
		local d = SpireGear.defOf(it)
		if d and d.kind == "armour" then
			return it
		end
	end
end

-- Pure: does this "upgrade" ask for a worn piece rather than the weapon?
function SpireGear.asksArmour(lower)
	if MsgContains(lower, "armour") or MsgContains(lower, "armor") then
		return true
	end
	for _, w in ipairs(SpireGear.ARMOUR_WORDS) do
		if MsgContains(lower, w[1]) then
			return true
		end
	end
	return false
end

-- CR5 exploit review: an offer is made for one item, but the "yes" can come later. Between the two a player could
-- trade, drop or sell that item, then say "yes" and have the Weaponsmith break down or remake a weapon that now
-- belongs to someone else (and pay the shards or the new weapon to the one who sold it). So every "yes" first checks
-- that the very same item is still in this player's hands (or worn, for armour).
function SpireGear.stillHeld(player, item)
	if not item then
		return false
	end
	for _, slot in ipairs({ CONST_SLOT_LEFT, CONST_SLOT_RIGHT, CONST_SLOT_ARMOR, CONST_SLOT_LEGS, CONST_SLOT_HEAD, CONST_SLOT_FEET }) do
		local it = player:getSlotItem(slot)
		if it and it == item then
			return true
		end
	end
	return false
end
local GONE = "You're not holding that piece any more. Hold it again and ask me once more."

-- Pure-ish: the weapon this player earned on a floor and whether it carries one now
function SpireGear.earnedMain(player, floor)
	return player:kv():scoped("spirebound"):get("gear_main_" .. floor)
end

function SpireGear.carriesMain(player, floor)
	for _, it in ipairs(SpireGear.carried(player)) do
		local d = SpireGear.defOf(it)
		if d and d.kind == "weapon" and d.floor == floor and d.source == "main" then
			return true
		end
	end
	return false
end

function SpireGear.talk(npc, handler, player, msg, npcName)
	if msg:sub(1, 1) == "!" then
		return false -- a player command said near an NPC (e.g. !upgrade) is not talk
	end
	if SpireRumours and SpireRumours.talk(npc, handler, player, msg, npcName) then
		return true -- adventure layer 4.7: innkeepers answer "rumour" (every generated NPC passes its talk through here)
	end
	if npcName ~= SpireGear.WEAPONSMITH then
		return false
	end
	local pid = player:getId()
	local lower = msg:lower()
	local say = function(text) handler:say(text, npc, player) end
	if MsgContains(lower, "yes") and pending[pid] then
		local run = pending[pid]
		pending[pid] = nil
		say(run())
		return true
	end
	if MsgContains(lower, "upgrade") then
		local item
		if SpireGear.asksArmour(lower) then
			item = armourPiece(player, lower)
		else
			item = SpireGear.mainWeapon(player)
		end
		if not item then
			say("Hold the weapon in your hand and I'll look at it: any sword, axe, club, bow, crossbow, wand or rod. For something you wear, put it on and say {upgrade armour}, {upgrade helmet}, {upgrade legs}, {upgrade boots} or {upgrade shield}.")
			return true
		end
		local ok, cost = SpireGear.upgradeCheck(item, SpireGear.playerWallet(player))
		if not ok then
			say(cost)
			return true
		end
		pending[pid] = function()
			if not SpireGear.stillHeld(player, item) then
				return GONE
			end
			local done, text = SpireGear.upgradeWith(item, SpireGear.playerWallet(player))
			if done then
				player:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
			end
			return text
		end
		if cost.lastBlow then -- FB8: the climber's Last Blow Shard takes the place of the shards
			say(string.format("%s to tier %d: your Last Blow Shard and %d gold. Shall I? Say {yes}.", item:getName(), cost.tier, cost.gold))
		else
			say(string.format("%s to tier %d: %d %s and %d gold. Shall I? Say {yes}.", item:getName(), cost.tier, cost.count,
				SpireGearData.tokenNames[cost.shard][2], cost.gold))
		end
		return true
	end
	if MsgContains(lower, "reforge") then
		local item, d = SpireGear.mainWeapon(player)
		if not item then
			say("Hold the weapon you want reforged.")
			return true
		end
		local family = lower:match("reforge%s+(%a+)")
		if not family then
			say(string.format("Into what? Say {reforge} and a family: %s. It costs %d gold; the tier stays, familiarity starts again.",
				SpireGear.familiesOf(d.vocation, d.floor), SpireGearData.REFORGE_FEE * d.floor))
			return true
		end
		pending[pid] = function()
			if not SpireGear.stillHeld(player, item) then
				return GONE
			end
			local new, text = SpireGear.reforgeWith(item, family, SpireGear.playerWallet(player), player)
			return text
		end
		say(string.format("Reforge %s into a %s for %d gold? Its familiarity starts again. Say {yes}.", item:getName(), family,
			SpireGearData.REFORGE_FEE * d.floor))
		return true
	end
	if MsgContains(lower, "dirk") or MsgContains(lower, "off-hand") or MsgContains(lower, "offhand") then -- ST1: off-hand blades
		local b = SpireOffhand.def("climbers_dirk")
		pending[pid] = function()
			if not SpireGear.playerWallet(player).pay(b.price) then
				return string.format("A %s costs %d gold.", b.name, b.price)
			end
			local item = SpireOffhand.create(b.id)
			if not item or player:addItemEx(item, false, INDEX_WHEREEVER, FLAG_NOLIMIT) ~= RETURNVALUE_NOERROR then
				if item then
					item:remove()
				end
				player:setBankBalance(player:getBankBalance() + b.price)
				return "You have no room for it. Your gold is in your bank."
			end
			return string.format("Here: a %s. Hold it in your shield hand: a Reaver's off-hand strikes after every hit.", b.name)
		end
		say(string.format("An off-hand blade for the shield hand: the %s, attack %d, for %d gold. Only a Reaver knows how to strike with it. Say {yes}.", b.name, b.attack, b.price))
		return true
	end
	if MsgContains(lower, "retune") then
		local ok, plan = SpireGear.retuneCheck(player)
		if not ok then
			say(plan)
			return true
		end
		pending[pid] = function()
			local done, text = SpireGear.retuneWith(player, SpireGear.playerWallet(player))
			if done then
				player:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
			end
			return text
		end
		say(string.format("I can move the tiers of your %s (tier %d) into the %s in your hand: it becomes tier %d, and the %s goes back to tier 0. Familiarity stays where it is. %d gold. Shall I? Say {yes}.",
			plan.source:getName(), SpireGear.state(plan.source).tier, plan.target:getName(), plan.newTier, plan.source:getName(), plan.fee))
		return true
	end
	if MsgContains(lower, "refine") then -- QA5: Poor to Average, Average to Fine (never Masterwork)
		local item = SpireGear.mainWeapon(player)
		if not item then
			say("Hold the weapon you want refined in your hand. I can take a Poor one to Average, and an Average one to Fine.")
			return true
		end
		local ok, cost = SpireGear.refineCheck(item, SpireGear.playerWallet(player))
		if not ok then
			say(cost)
			return true
		end
		pending[pid] = function()
			if not SpireGear.stillHeld(player, item) then
				return GONE
			end
			local done, text = SpireGear.refineWith(item, SpireGear.playerWallet(player))
			if done then
				player:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
				if SpireArbiter and SpireArbiter.noteContent then
					SpireArbiter.noteContent(os.time(), "weapon_refined", cost.to)
				end
			end
			return text
		end
		say(string.format("%s to %s quality: %d %s and %d gold. It never fails, and the tier and familiarity stay. Shall I? Say {yes}.",
			item:getName(), cost.to:sub(1, 1):upper() .. cost.to:sub(2), cost.count, SpireGearData.tokenNames[cost.shard][2], cost.gold))
		return true
	end
	if MsgContains(lower, "salvage") then -- QA5: break a weapon down for shards; Masterwork only after asking twice
		local item = SpireGear.mainWeapon(player)
		if not item then
			say("Hold the weapon you want broken down in your hand. Poor gives a rough Hearth Shard, Average a cut one, Fine a flawless one.")
			return true
		end
		local ok, plan = SpireGear.salvageCheck(item)
		if not ok then
			say(plan)
			return true
		end
		local function finish()
			if not SpireGear.stillHeld(player, item) then
				return GONE
			end
			local done, text = SpireGear.salvageWith(item, player)
			if done and SpireArbiter and SpireArbiter.noteContent then
				SpireArbiter.noteContent(os.time(), "weapon_salvaged", plan.quality)
			end
			return text
		end
		local shards = string.format("%d %s", plan.count, SpireGearData.tokenNames[plan.shard][plan.count == 1 and 1 or 2])
		local tierNote = plan.tier > 0 and string.format(" Its tier %d is lost with it: {retune} first if you want to keep the tiers.", plan.tier) or ""
		if plan.quality == "masterwork" then
			pending[pid] = function()
				pending[pid] = finish
				return "Are you certain? A Masterwork is never made again; only the Spire's most dangerous creatures carry one. Say {yes} once more and I break it."
			end
			say(string.format("Break down %s? That is Masterwork steel. You would get %s.%s Say {yes} if you mean it.", item:getName(), shards, tierNote))
			return true
		end
		pending[pid] = finish
		say(string.format("Break down %s for %s?%s Say {yes}.", item:getName(), shards, tierNote))
		return true
	end
	if MsgContains(lower, "masterwork") or MsgContains(lower, "quality") then
		local count = player:kv():scoped("spirebound"):get("mw_count") or 0
		local hint = count >= SpireGearData.MASTERWORK_CAP * 0.5 and " You've fought enough of them: the Spire owes you one."
			or " Keep hunting the dangerous ones and one will come."
		say("Every class weapon has a quality: Poor (5% weaker), Average, Fine (5% stronger) or Masterwork (10% stronger). I can {refine} up to Fine. Masterwork is never made: only elites, the bosses and the Spire's rarest creatures carry one." .. hint)
		return true
	end
	if MsgContains(lower, "replace") then
		local id = SpireGear.earnedMain(player, 1)
		if not id then
			say("You have no weapon from Captain Dorrow yet. Reach level 10 and see him at Hearthgate's north gate.")
			return true
		end
		if SpireGear.carriesMain(player, 1) then
			say("You still carry your weapon. I only replace a lost one.")
			return true
		end
		local fee = SpireGearData.REISSUE_FEE
		pending[pid] = function()
			if SpireGear.carriesMain(player, 1) then -- CR5: checked again at the "yes" (it may have come back meanwhile)
				return "You still carry your weapon. I only replace a lost one."
			end
			if not SpireGear.playerWallet(player).pay(fee) then
				return string.format("A new one costs %d gold.", fee)
			end
			local item, where = SpireGear.equip(player, id)
			if not item then
				player:setBankBalance(player:getBankBalance() + fee) -- never keep the money for nothing
				return "You have no room for it. I've put your gold back in your bank account."
			end
			SpireGear.markReissued(item) -- CR5: a replacement can't be broken down for shards
			SpireGear.whereNote(player, where)
			return "Here: a new " .. item:getName() .. ", tier 0. Look after this one." .. SpireGear.whereLine(where)
		end
		say(string.format("Lost it? I can make you a new one, tier 0, for %d gold. Say {yes}.", fee))
		return true
	end
	return false
end

-- ---------------------------------------------------------------- Captain Dorrow: the barracks' weapon at level 10
local choosing = {} -- player id -> true while picking a family
SpireCleanup.add(function(pid) choosing[pid] = nil end)

function SpireGear.giveMain(player, family)
	local voc = player:getVocation():getBaseId()
	local d = SpireGear.mainFor(voc, 1, family)
	if not d then
		return nil
	end
	local item, where = SpireGear.equip(player, d.id)
	if item then
		player:kv():scoped("spirebound"):set("gear_main_1", d.id)
		player:getPosition():sendMagicEffect(CONST_ME_MAGIC_GREEN)
	end
	return item, where
end

-- Party playtest 2026-11-26 (hand-off P1-5, P2-8): Mastery and familiarity only grow while the barracks weapon is in
-- hand, and a tank who never moved it out of the backpack had no Mastery at level 21. So the weapon goes straight into
-- the weapon hand; whatever was there moves to the backpack. If that can't be done (no room for the old weapon, or a
-- two-handed weapon and a full shield hand), it goes to the backpack (or the Store Inbox) as before.
-- Second result: "hand", "bag" or "inbox".
function SpireGear.equip(player, id)
	local backpack = player:getSlotItem(CONST_SLOT_BACKPACK)
	local old = player:getSlotItem(CONST_SLOT_LEFT)
	if old and backpack and backpack:isContainer() and backpack:getEmptySlots(false) > 0 then
		old:moveTo(backpack)
		old = player:getSlotItem(CONST_SLOT_LEFT)
	end
	if not old then
		local item = SpireGear.create(id)
		-- worn slots check carrying weight even with FLAG_NOLIMIT (lib/spirebound/give.lua), and the client check on
		-- 2026-11-26 found an overloaded Vanguard with an empty hand: lift the limit for this one moment
		local cap = player.getCapacity and player:getCapacity()
		if cap then
			player:setCapacity(cap + 1000000 * 100)
		end
		local ret = item and player:addItemEx(item, false, CONST_SLOT_LEFT, FLAG_NOLIMIT)
		if cap then
			player:setCapacity(cap)
		end
		if ret == RETURNVALUE_NOERROR then
			SpireGear.claim(item, player) -- bonded to the character it is given to (WA1)
			return item, "hand"
		end
		if item then
			item:remove()
		end
	end
	return SpireGear.make(player, id)
end

-- What Dorrow / Garrick say about where the weapon went: short, because a long reply is drawn over the top of the screen
-- (Dorrow play, 2026-12-23); the rest goes to the Server Log (SpireGear.whereNote).
function SpireGear.whereLine(where)
	if where == "hand" then
		return " It's in your hand now."
	elseif where == "inbox" then
		return " Your backpack was full: it's in your Store Inbox."
	end
	return " It's in your backpack: drag it into your weapon hand."
end

function SpireGear.whereNote(player, where)
	if where == "hand" then
		player:sendTextMessage(MESSAGE_STATUS, "Your new weapon is in your hand; what you held before is in your backpack.")
	end
	player:sendTextMessage(MESSAGE_STATUS, "Keep the weapon in your hand: your familiarity and Mastery with it only grow while you hold it.")
end

function SpireGear.dorrowTalk(npc, handler, player, msg)
	if msg:sub(1, 1) == "!" then
		return false -- a player command said near an NPC (e.g. !upgrade) is not talk
	end
	local lower = msg:lower()
	local pid = player:getId()
	local voc = player:getVocation():getBaseId()
	local say = function(text) handler:say(text, npc, player) end
	if choosing[pid] then
		for family in SpireGear.familiesOf(voc, 1):gmatch("%a+") do
			if MsgContains(lower, family) or (family == "club" and MsgContains(lower, "mace")) then
				choosing[pid] = nil
				local item, where = SpireGear.giveMain(player, family)
				if item then
					say("Here: the " .. item:getName() .. ", yours to keep." .. SpireGear.whereLine(where) .. " Ask me for a {quest} to temper it.")
					SpireGear.whereNote(player, where)
				else
					say("Make room in your backpack first, then ask me for a {weapon} again.")
				end
				return true
			end
		end
	end
	local offer = SpireGear.dorrowOffer(player:getLevel(), voc, SpireGear.earnedMain(player, 1))
	local asksWeapon = MsgContains(lower, "weapon")
	local asksQuest = MsgContains(lower, "quest") or MsgContains(lower, "mission") or MsgContains(lower, "help")
	-- Dorrow play, 2026-12-23: "quest" while the choice was open repeated the whole weapon offer
	if choosing[pid] and asksQuest and offer == "offer" then
		local fams = {}
		for family in SpireGear.familiesOf(voc, 1):gmatch("%a+") do
			table.insert(fams, "{" .. family .. "}")
		end
		say("Pick your weapon first: " .. table.concat(fams, " or ") .. ". Then ask me for a {quest}.")
		return true
	end
	if offer == "offer" and (asksWeapon or asksQuest) then
		local fams, only = {}, nil
		for family in SpireGear.familiesOf(voc, 1):gmatch("%a+") do
			table.insert(fams, "{" .. family .. "}")
			only = family
		end
		if #fams == 1 then -- party playtest 2026-11-26 (hand-off P2-9): "Which kind: {rod}?" with one choice
			local item, where = SpireGear.giveMain(player, only)
			if item then
				say("Level " .. player:getLevel() .. "! The barracks owes you a weapon: the " .. item:getName() .. "." .. SpireGear.whereLine(where) .. " Ask me for a {quest} to temper it.")
				SpireGear.whereNote(player, where)
			else
				say("Make room in your backpack first, then ask me for a {weapon} again.")
			end
			return true
		end
		choosing[pid] = true
		say("Level " .. player:getLevel() .. "! The barracks owes you a weapon. Which kind: " .. table.concat(fams, " or ") .. "?")
		return true
	end
	if asksWeapon then
		if offer == "too_low" then
			say("Come back at level " .. SpireGear.MAIN_LEVEL .. " and the barracks will give you a weapon of your own.")
		elseif offer == "has" then
			say("You already have the barracks' weapon. Weaponsmith Garrick can {upgrade} it with Hearth Shards, or {replace} it if you lost it.")
		else
			say("Choose your path with Registrar Maelis first.")
		end
		return true
	end
	return false
end

-- Gear a character already owns picks up changed numbers when they log in (Floor 1 review B4-1: the barracks' melee
-- weapons got an attack of their own, and weapons made before that still carried the plain sword's).
local refresh = CreatureEvent("SpireGearRefresh")
function refresh.onLogin(player)
	for _, it in ipairs(SpireGear.carried(player)) do
		if SpireGear.defOf(it) then
			SpireGear.setState(it, {})
		end
	end
	return true
end
refresh:register()
