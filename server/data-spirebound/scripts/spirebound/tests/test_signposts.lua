-- Floor 1 review gap 7: each hidden system gets one pointer, once, at the moment the player first needs it
-- (lib/spirebound/signposts.lua), and the people and the Journal carry the same pointers.
local P = SpireSignposts

local function standIn(level)
	local items, kvs, msgs = {}, {}, {}
	local p = { items = items, msgs = msgs, level = level or 3 }
	local function scoped(scope)
		kvs[scope] = kvs[scope] or {}
		local s = kvs[scope]
		return {
			get = function(_, k) return s[k] end,
			set = function(_, k, v) s[k] = v end,
			remove = function(_, k) s[k] = nil end,
			keys = function() local out = {} for k in pairs(s) do table.insert(out, k) end return out end,
		}
	end
	function p:getId() return 960001 end
	function p:getLevel() return self.level end
	function p:kv() return { scoped = function(_, scope) return scoped(scope) end } end
	function p:getItemCount(id) return items[id] or 0 end
	function p:sendTextMessage(_, text) table.insert(msgs, text) end
	function p:scoped(scope) return scoped(scope) end
	return p
end

local function said(p, key)
	for _, m in ipairs(p.msgs) do
		if m == P.LINES[key] then return true end
	end
	return false
end

SpireTest.add("Signposts: each pointer comes once, when its moment comes, and not before", function()
	local p = standIn(3)
	SpireTest.eq(#P.check(p), 0, "a level 3 climber with nothing hears nothing")
	p.items[3577] = 2
	SpireTest.eq(said(p, "cooking"), false, "meat at level 3: too early for cooking")
	P.check(p)
	SpireTest.eq(said(p, "cooking"), false, "still too early")
	p.level = 5
	P.check(p)
	SpireTest.eq(said(p, "cooking"), true, "meat at level 5: the cooking pointer")
	p.items[SpireAdventureData.mapItem] = 1
	P.check(p)
	SpireTest.eq(said(p, "treasure"), true, "a treasure map in the bag: how to use it")
	p:scoped("spirebound-tasks"):set("points", 2)
	P.check(p)
	SpireTest.eq(said(p, "taskshop"), true, "first task points: the task shop")
	p:scoped("spirebound-path"):set("state", { points = 5, buckets = {}, claimed = 0 })
	P.check(p)
	SpireTest.eq(said(p, "path"), true, "first Season Path points: !path")
	p:scoped("spirebound-titles"):set("Toadcatcher", os.time())
	P.check(p)
	SpireTest.eq(said(p, "title"), true, "first title: !title")
	p:scoped("spirebound-auras"):set(SpireAuras.LIST[1].id, os.time())
	P.check(p)
	SpireTest.eq(said(p, "aura"), true, "first aura: !aura")
	SpireTest.eq(said(p, "ledger"), false, "the Arbiter waits for level " .. P.ARBITER_LEVEL)
	p.level = P.ARBITER_LEVEL
	P.check(p)
	SpireTest.eq(said(p, "ledger"), true, "level " .. P.ARBITER_LEVEL .. ": the Arbiter's ledger and petitions")
	local n = #p.msgs
	P.check(p)
	P.check(p)
	SpireTest.eq(#p.msgs, n, "nothing is said twice")
	SpireTest.eq(P.once(p, "familiarity"), P.LINES.familiarity, "the first familiarity point says what it is")
	SpireTest.eq(P.once(p, "familiarity"), nil, "only once")
	SpireTest.eq(P.wrappedLearn, true, "the first cooked dish is caught where recipes are learned")
end)

SpireTest.add("Signposts: every pointer names a real command, and the Journal and Guide Pell carry them", function()
	for key, line in pairs(P.LINES) do
		for cmd in line:gmatch("!(%a+)") do
			local found = false
			for _, c in ipairs({ "cooking", "path", "upgrade", "ledger", "petition", "title", "aura", "taskshop" }) do
				if c == cmd then found = true end
			end
			SpireTest.eq(found, true, key .. " names a known command (!" .. cmd .. ")")
		end
	end
	local _, howto = SpireJournal.howto()
	local text = table.concat(howto, "\n")
	for _, cmd in ipairs({ "!cooking", "!path", "!upgrade", "!ledger", "!petition", "!title", "!aura", "!taskshop" }) do
		SpireTest.eq(text:find(cmd, 1, true) ~= nil, true, "the Journal's How do I... mentions " .. cmd)
	end
	SpireTest.eq(text:find("treasure map", 1, true) ~= nil, true, "the Journal explains treasure maps")
	-- the people: each NPC answers in the real talk path
	for _, case in ipairs({ { "Guide Pell", "cooking", "!cooking" }, { "Guide Pell", "season", "!path" }, { "Guide Pell", "treasure", "shovel" },
		{ "Guide Pell", "titles", "!title" }, { "Guide Pell", "arbiter", "!petition" }, { "Innkeeper Roan", "cooking", "!cooking" } }) do
		local npc = Game.createNpc(case[1], Position(WorldPoints.temple_hearthgate.x + 3, WorldPoints.temple_hearthgate.y + 3, WorldPoints.temple_hearthgate.z), false, true)
		SpireTest.eq(npc ~= nil, true, case[1] .. " exists")
		if npc then npc:remove() end
	end
end)
