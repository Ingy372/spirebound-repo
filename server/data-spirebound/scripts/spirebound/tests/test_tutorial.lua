-- Roadmap R11: the Arrival Yard's gates, the yard boundary and the Journal's "How do I..." page.
local function walkable(pos)
	local t = Tile(pos)
	return t ~= nil and t:getGround() ~= nil and t:isWalkable(false, false, false, false, true)
end

SpireTest.add("tutorial: every gate has a hint for the player who is not ready yet", function()
	for _, step in ipairs(SpireTutorial.STEPS) do
		SpireTest.eq(type(SpireTutorial.HELP[step]), "string", "a hint for the " .. step .. " gate")
	end
end)

SpireTest.add("tutorial: each gate opens only after its step and the ones before it", function()
	local done = {}
	local function d(s)
		return done[s] == true
	end
	SpireTest.eq((SpireTutorial.gateOpen("kill", d)), false, "gate 1 is shut before a rat falls")
	local _, missing = SpireTutorial.gateOpen("potion", d)
	SpireTest.eq(missing, "kill", "the hint names the first thing still to do")
	done.kill = true
	SpireTest.eq((SpireTutorial.gateOpen("kill", d)), true, "gate 1 opens after the kill")
	SpireTest.eq((SpireTutorial.gateOpen("loot", d)), false, "gate 2 still needs the loot")
	done.loot, done.spells = true, true
	SpireTest.eq((SpireTutorial.gateOpen("spells", d)), true, "gate 3 opens after !spells")
	SpireTest.eq((SpireTutorial.gateOpen("potion", d)), false, "gate 4 needs the potion")
	done.potion = true
	SpireTest.eq((SpireTutorial.gateOpen("potion", d)), true, "the last gate opens")
end)

SpireTest.add("tutorial: the gates stand on the path, and the yard holds the Registrar", function()
	for _, step in ipairs(SpireTutorial.STEPS) do
		for i = 1, 2 do
			local p = WorldPoints["tutorial_gate_" .. step .. "_" .. i]
			-- C1: a closed, click-to-open gate door (nobody walks onto it; the old open gap could be pushed through)
			local tile = p and Tile(p)
			local door = tile and tile:getItemById(SpireTutorial.DOOR_CLOSED)
			SpireTest.eq(door ~= nil and door:getActionId() == SpireTutorial.GATE_AID, true, step .. " gate " .. i .. " holds a closed gate door")
			SpireTest.eq(walkable(p), false, step .. " gate " .. i .. " can't be walked onto while closed")
		end
	end
	SpireTest.eq(SpireTutorial.inYard(WorldPoints.tutorial_spawn), true, "the spawn is in the yard")
	SpireTest.eq(SpireTutorial.inYard(WorldPoints.tutorial_registrar), true, "the Registrar is in the yard")
	SpireTest.eq(SpireTutorial.inYard(WorldPoints.temple_hearthgate), false, "Hearthgate is not")
	local a, b = WorldPoints.tutorial_gate_kill_1, WorldPoints.tutorial_gate_potion_1
	SpireTest.eq(a.x < b.x and b.x < WorldPoints.tutorial_registrar.x, true, "gates run west to east, the Registrar last")
end)

SpireTest.add("tutorial: the Journal has a How do I page", function()
	local r = SpireJournal.build({}, "howto")
	SpireTest.eq(r and r.title, "How do I...", "the page exists")
	SpireTest.eq(#(r.lines or {}) >= 10, true, "it answers at least ten questions")
end)

-- NR6(b): with autoloot the rat's cheese lands in the backpack by itself; eating it before the loot gate used to keep
-- that gate shut, because the loot step was only written down when a gate looked at the backpack.
SpireTest.add("tutorial: a cheese seen in the backpack opens the loot gate even after it is eaten (NR6b)", function()
	local store = kv.scoped("spiretest-tutorial-cheese")
	local p = { cheese = 0, msgs = {} }
	function p:getVocation() return Vocation(0) end
	function p:getItemCount(id) return id == SpireTutorial.CHEESE and self.cheese or 0 end
	function p:kv() return { scoped = function() return store end } end
	function p:sendTextMessage(_, m) table.insert(self.msgs, m) end
	function p:getPosition() return WorldPoints.tutorial_spawn end
	for _, s in ipairs(SpireTutorial.STEPS) do
		store:remove(s)
	end
	store:set("kill", true)
	local function lootGate()
		return (SpireTutorial.gateOpen("loot", function(s) return SpireTutorial.done(p, s) end))
	end
	SpireTest.eq(SpireTutorial.noteCheese(p), false, "nothing to write down before the cheese arrives")
	p.cheese = 1 -- autoloot puts the cheese in the backpack
	SpireTest.eq(SpireTutorial.noteCheese(p), true, "the cheese in the backpack is written down")
	SpireTest.eq(#p.msgs, 1, "and the player is told the gate is open")
	p.cheese = 0 -- eaten on the way to the gate
	SpireTest.eq(lootGate(), true, "the loot gate is open with the cheese eaten")
	SpireTest.eq(SpireTutorial.noteCheese(p), false, "written down once")
	-- a character with a class has left the yard: nothing is written for it
	store:remove("loot")
	p.cheese = 1
	function p:getVocation() return Vocation(1) end
	SpireTest.eq(SpireTutorial.noteCheese(p), false, "nothing for a character with a class")
	for _, s in ipairs(SpireTutorial.STEPS) do
		store:remove(s)
	end
end)

-- First-hours playtest, 2026-12-23: 48 cheese from the cellar made the Proving's loot "too heavy".
SpireTest.add("tutorial: a rat leaves no cheese for someone who already carries enough", function()
	local pos = WorldPoints.tutorial_pen
	local function body()
		local c = Game.createItem(2853, 1, pos) -- a bag stands in for the rat's body
		c:addItem(SpireTutorial.CHEESE, 1)
		c:addItem(3031, 2)
		return c
	end
	local function owner(n) return { getItemCount = function(_, id) return id == SpireTutorial.CHEESE and n or 0 end } end
	local a = body()
	SpireTest.eq(SpireTutorial.trimCheese(a, owner(0)), 0, "a new player gets the cheese")
	SpireTest.eq(a:getItemCountById(SpireTutorial.CHEESE), 1, "it stays in the body")
	local b2 = body()
	SpireTest.eq(SpireTutorial.trimCheese(b2, owner(SpireTutorial.CHEESE_ENOUGH)), 1, "enough already: the cheese is taken out")
	SpireTest.eq(b2:getItemCountById(SpireTutorial.CHEESE), 0, "no cheese left in the body")
	SpireTest.eq(b2:getItemCountById(3031), 2, "the coins stay")
	SpireTest.eq(SpireTutorial.trimCheese(body(), nil), 0, "no owner: left alone")
	SpireTest.eq(SpireTutorial.DOORWAY_HINT:find("safe", 1, true) ~= nil, true, "the cellar doorway hint says it is safe")
	for _, it in ipairs(Tile(pos):getItems() or {}) do
		if it:getId() == 2853 then it:remove() end
	end
end)

