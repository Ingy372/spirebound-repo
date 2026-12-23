-- Blood Marks (DESIGN.md 6.3, roadmap FB9): a kill on Contested ground (each floor's apex spawn; Deadzone keeps
-- Contested rules) gives no skull (SpirePvP.unjustWeight) and earns each fighter in the kill one Blood Mark, spent at
-- Bounty Warden Cass in Hearthgate on potions and titles. The victim drops more of what they carry. All numbers are
-- Claude's call (Q170). Marks are a count on the character, so they are bound by nature: they cannot be traded.
-- Called from the PvP death handler (scripts/spirebound/pvp.lua), which already knows who took part in the kill.

SpireBloodMarks = {
	REPEAT = 30 * 60, -- the same fighter earns a mark on the same victim at most once in 30 minutes
	LEVEL_GAP = 30, -- no mark for killing someone more than 30 levels below you
	DROP_CHANCE = 15, -- per cent: each loose thing in the victim's backpack falls into the corpse (on top of the usual loss)
	ZONES = { contested = true, deadzone = true },
	-- what Cass sells for marks (Claude's call): supplies at about 1,000 gold a mark, titles as the cosmetic line
	WARES = {
		{ key = "health", name = "10 strong health potions", cost = 1, item = 236, count = 10 },
		{ key = "mana", name = "10 strong mana potions", cost = 1, item = 237, count = 10 },
		{ key = "blooded", name = "the title Blooded", cost = 5, title = "Blooded" },
		{ key = "bloodsworn", name = "the title Bloodsworn", cost = 25, title = "Bloodsworn" },
	},
	trace = nil, -- the last kill, for the test copies' checks
	ignoreIp = false, -- only the test copies (dev_blood_marks.lua), whose test characters all play from this PC
}
local B = SpireBloodMarks

-- Pure: does this fighter earn a mark for this kill? f and v = { guid, level, guild, party, ip }; last = when f last
-- marked v (or nil); partners = the victim's recent party partners { [guid] = true }. Returns ok, why.
function B.earns(f, v, zone, now, last, partners)
	if not B.ZONES[zone] then
		return false, "not Contested ground"
	end
	if f.guid == v.guid then
		return false, "yourself"
	end
	if f.guild and f.guild ~= 0 and f.guild == v.guild then
		return false, "a guildmate"
	end
	if f.party and f.party ~= 0 and f.party == v.party then
		return false, "a party member"
	end
	if partners and partners[f.guid] then
		return false, "partied together today"
	end
	if f.ip and f.ip ~= 0 and f.ip == v.ip and not B.ignoreIp then
		return false, "the same connection"
	end
	if v.level < f.level - B.LEVEL_GAP then
		return false, "far below your level"
	end
	if last and now - last < B.REPEAT then
		return false, "marked the same climber within 30 minutes"
	end
	return true
end

-- Pure: the ware a word asks for
function B.ware(word)
	word = (word or ""):lower()
	for _, w in ipairs(B.WARES) do
		if word:find(w.key, 1, true) then
			return w
		end
	end
	return nil
end

local function store(player)
	return player:kv():scoped("spirebound-bloodmarks")
end

function B.count(player)
	return store(player):get("count") or 0
end

function B.add(player, n)
	local c = math.max(0, B.count(player) + n)
	store(player):set("count", c)
	return c
end

-- Does an item stay on a victim (bound)? Spirebound pieces, named keepsakes, Last Blow Shards and anything that
-- cannot be picked up stay; ordinary loot, supplies, gold and Tibia's own gear may fall.
function B.bound(item)
	local it = ItemType(item:getId())
	if not it:isPickupable() or not it:isMovable() then
		return true
	end
	if item:hasAttribute(ITEM_ATTRIBUTE_NAME) then
		return true
	end
	if SpireFirstKill and SpireFirstKill.isShard(item) then
		return true
	end
	local d = SpireGear and SpireGear.defOf(item)
	if d and not SpireGear.isOrdinary(d) then
		return true
	end
	return false
end

-- The victim drops more: each loose, unbound thing in the backpack (and in bags inside it) may fall into the corpse
function B.dropMore(player, corpse, roll)
	local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
	if not bag or not corpse or not corpse:isContainer() then
		return 0
	end
	roll = roll or function() return math.random(1, 100) end
	local fall = {}
	for _, it in ipairs(bag:getItems(true)) do
		if not it:isContainer() and not B.bound(it) and roll() <= B.DROP_CHANCE then
			table.insert(fall, it)
		end
	end
	local n = 0
	for _, it in ipairs(fall) do
		if it:moveTo(corpse) then
			n = n + 1
		end
	end
	return n
end

local function info(p)
	local party = p:getParty()
	local leader = party and party:getLeader()
	return { guid = p:getGuid(), level = p:getLevel(), guild = p:getGuild() and p:getGuild():getId() or 0,
		party = leader and leader:getGuid() or 0, ip = p:getIp() }
end

-- From the PvP death handler: parts = SpirePvP.participants (everyone with a real share of the kill)
function B.onKill(victim, parts, zone, corpse, now)
	if not B.ZONES[zone] then
		return
	end
	local v = info(victim)
	local partners = SpirePvP.partnersOf(victim:getGuid(), now) or {}
	local marked, refused = {}, {}
	for _, part in ipairs(parts) do
		local p = Player(part.guid)
		if p then
			local s = store(p)
			local seen = s:get("last") or {}
			local ok, why = B.earns(info(p), v, zone, now, seen[tostring(v.guid)], partners)
			if ok then
				seen[tostring(v.guid)] = now
				s:set("last", seen)
				local c = B.add(p, 1)
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Blood Mark earned for %s (%d in all). Bounty Warden Cass in Hearthgate trades them.", victim:getName(), c))
				table.insert(marked, p:getName())
			else
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("No Blood Mark for %s (%s).", victim:getName(), why))
				table.insert(refused, p:getName() .. ": " .. why)
			end
		end
	end
	local dropped = B.dropMore(victim, corpse)
	if dropped > 0 then
		victim:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("You fell on Contested ground: %d of the things you carried fell with you.", dropped))
	end
	B.trace = { victim = victim:getName(), marked = marked, refused = refused, dropped = dropped }
	logger.info("[Spirebound] Contested kill of {}: marks to {}; refused {}; {} things fell", victim:getName(),
		#marked > 0 and table.concat(marked, ", ") or "nobody", #refused > 0 and table.concat(refused, "; ") or "none", dropped)
end

-- Bounty Warden Cass's side (npc/hearthgate_bounty_warden.lua): "marks", "wares", "buy <ware>" then "yes"
function B.wareList()
	local parts = {}
	for _, w in ipairs(B.WARES) do
		table.insert(parts, string.format("{%s}: %s for %d", w.key, w.name, w.cost))
	end
	return table.concat(parts, "; ")
end

function B.buy(player, w)
	if B.count(player) < w.cost then
		return false, string.format("That costs %d Blood Marks and you have %d.", w.cost, B.count(player))
	end
	if w.title then
		local titles = player:kv():scoped("spirebound-titles")
		if titles:get(w.title) then
			return false, "You already carry that title."
		end
		titles:set(w.title, os.time())
	else
		local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
		local made = Game.createItem(w.item, w.count)
		if not made or not bag or bag:addItemEx(made) ~= RETURNVALUE_NOERROR then
			if made then
				made:remove()
			end
			return false, "Make room in your backpack first."
		end
	end
	local left = B.add(player, -w.cost)
	logger.info("[Spirebound] {} spent {} Blood Marks on {} ({} left)", player:getName(), w.cost, w.name, left)
	return true, string.format("Done: %s. You have %d Blood Marks left.", w.name, left)
end
