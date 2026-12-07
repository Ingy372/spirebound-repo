-- NF3 (second night run): Elder Sproutlings pile up in Sproutling Glade. At most three live there at once (a seedling
-- that would grow a fourth withers), and an elder nobody is near withers after a while. Runs the real seedling code
-- (plant, grow) on the real map.
local function glade()
	for _, g in ipairs(SpireWilds.grounds) do
		if g.id == "starter_south" then
			return g
		end
	end
end

local function eldersIn(g)
	local n = 0
	local cx, cy = math.floor((g.x1 + g.x2) / 2), math.floor((g.y1 + g.y2) / 2)
	local rx, ry = math.ceil((g.x2 - g.x1) / 2) + 1, math.ceil((g.y2 - g.y1) / 2) + 1
	for _, c in ipairs(Game.getSpectators(Position(cx, cy, g.z), false, false, rx, rx, ry, ry) or {}) do
		if c:isMonster() and c:getName() == "Elder Sproutling" then
			n = n + 1
		end
	end
	return n
end

SpireTest.add("NF3: a seedling that would grow a fourth Elder Sproutling in the glade withers instead", function()
	local g = glade()
	SpireTest.eq(g ~= nil, true, "Sproutling Glade is a ground")
	local c = SpireFeatures.conf("starter_south", "seedling")
	SpireTest.eq(c.max_elders, 3, "three elders at most")
	SpireTest.eq(c.wither, 600, "an elder nobody fights withers after 10 minutes")
	local made = {}
	local centre = Position(math.floor((g.x1 + g.x2) / 2), math.floor((g.y1 + g.y2) / 2), g.z)
	for _ = 1, c.max_elders - eldersIn(g) do
		local m = Game.createMonster(c.elder, centre, true, true)
		if m then
			table.insert(made, m)
		end
	end
	SpireTest.eq(eldersIn(g) >= c.max_elders, true, "the glade holds three elders")
	local before = eldersIn(g)
	-- a seedling on a free tile beside the first elder, then the real grow step
	local spot
	for dx = -3, 3 do
		local p = Position(centre.x + dx, centre.y + 2, centre.z)
		local t = Tile(p)
		if t and t:getGround() and not t:hasFlag(TILESTATE_PROTECTIONZONE) and not t:getTopCreature() then
			spot = p
			break
		end
	end
	SpireTest.eq(spot ~= nil, true, "a free tile for the seedling")
	if spot then
		local seed = SpireFeatures.plantSeedling(spot)
		SpireTest.eq(seed ~= nil, true, "the seedling is planted")
		SpireFeatures.growSeedling(spot, c.item)
		SpireTest.eq(eldersIn(g), before, "no fourth elder grew")
		local left = false
		for _, x in ipairs(Tile(spot):getItems() or {}) do
			if x:getActionId() == SpireFeatures.AID.seedling then
				left = true
			end
		end
		SpireTest.eq(left, false, "the seedling withered away")
	end
	SpireTest.eq(SpireFeatures.elderBusy(made[1] or Game.createMonster(c.elder, centre, true, true)), false,
		"an elder with nobody near counts as not fought")
	for _, m in ipairs(made) do
		if Monster(m:getId()) then
			m:remove()
		end
	end
end)
