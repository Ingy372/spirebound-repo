-- Roadmap QA1: cooking as a levelled skill with fight boosts (lib/spirebound/cooking.lua).
local C = SpireDepthData.cooking

SpireTest.add("cooking: recipes are found by their ingredients, in any order", function()
	SpireTest.eq(#C.dishes >= 10 and #C.dishes <= 15, true, "about twelve dishes")
	local function find(ids)
		local d = SpireCooking.byRecipe[SpireCooking.recipeKey(ids)]
		return d and d.id
	end
	SpireTest.eq(find({ 3582 }), "boar_roast", "ham alone: Boar Roast")
	SpireTest.eq(find({ 3728, 3582 }), "hunters_roast", "truffle + ham, either order: Hunter's Roast")
	SpireTest.eq(find({ 3582, 3728, 3582 }), "hunters_roast", "a repeated ingredient counts once")
	SpireTest.eq(find({ 5902 }), nil, "honeycomb alone is no dish")
	SpireTest.eq(find({ 3582, 3588 }), nil, "ham + berries is no dish")
	for _, dd in ipairs(C.dishes) do
		SpireTest.eq(ItemType(dd.item):getName(), dd.name, dd.id .. "'s item carries its name")
		SpireTest.eq(ItemType(dd.item):isPickupable(), true, dd.id .. " can be carried")
		SpireTest.eq(C.families[dd.family] ~= nil, true, dd.id .. " has a meal family")
		for _, i in ipairs(dd.recipe) do
			SpireTest.eq(C.ingredients[i] ~= nil, true, dd.id .. ": ingredient " .. i .. " is listed")
		end
	end
end)

SpireTest.add("cooking: the skill, burning, experience and quality follow design section 1", function()
	SpireTest.eq(SpireCooking.levelOf(0), 0, "no experience: Cooking 0")
	SpireTest.eq(SpireCooking.levelOf(SpireCooking.xpForNext(0)), 1, "the first level's experience: Cooking 1")
	SpireTest.eq(SpireCooking.levelOf(10 ^ 9), C.max, "Cooking stops at the top")
	local roast = SpireCooking.byId.boar_roast -- Cooking 6
	SpireTest.eq(SpireCooking.burnChance(5, roast.level), nil, "below the dish's level: can't cook it")
	SpireTest.eq(SpireCooking.burnChance(6, roast.level), C.burnAt, "at its level: 20% burn")
	SpireTest.eq(SpireCooking.burnChance(11, roast.level), C.burnAt / 2, "five above: half")
	SpireTest.eq(SpireCooking.burnChance(16, roast.level), 0, "ten above: never burns")
	SpireTest.eq(SpireCooking.xpFor(6, roast), C.dishXp[1], "a tier-1 dish's experience")
	SpireTest.eq(SpireCooking.xpFor(6 + C.outgrown, roast), 0, "outgrown by 20 levels: no experience")
	local ham = SpireCooking.byId.honey_glazed_ham -- tier 2 (Cooking 20)
	SpireTest.eq(ham.tier, 2, "Floor 1 has a tier-2 dish")
	SpireTest.eq(SpireCooking.xpFor(20, ham) > SpireCooking.xpFor(20, roast), true, "harder dishes give more")
	SpireTest.eq(select(2, SpireCooking.quality(20, ham)), 1, "a cook at the tier's level: plain")
	SpireTest.eq(SpireCooking.quality(40, ham), "Fine", "20 above the tier: Fine")
	SpireTest.eq(select(2, SpireCooking.quality(40, ham)), 1.25, "Fine: +25%")
	SpireTest.eq(SpireCooking.quality(60, ham), "Masterwork", "40 above: Masterwork")
	SpireTest.eq(SpireCooking.effect(ham, 1.25) > SpireCooking.effect(ham, 1), true, "a Fine dish gives the larger boost")
	local t = SpireCooking.titlesFor(25, 3, #C.dishes)
	SpireTest.eq(#t == 1 and t[1] == "Camp Cook", true, "Cooking 25: Camp Cook")
	SpireTest.eq(#SpireCooking.titlesFor(0, #C.dishes, #C.dishes), 1, "every dish found: the gourmet title")
end)

SpireTest.add("cooking: every hunting ground's hub has a fire to cook on", function()
	local missing = {}
	for _, g in ipairs(SpireWilds.grounds) do
		local camp = WorldPoints["camp_" .. g.id]
		if camp and camp.x < 2000 then
			if not SpireCooking.fireNear(camp, 4) then
				table.insert(missing, g.id)
			end
		end
	end
	SpireTest.eq(table.concat(missing, ","), "", "grounds with no fire by the hub")
end)

SpireTest.add("cooking: one meal at a time, with its boost, until it runs out", function()
	local store, conds = {}, {}
	local p = {}
	function p:getId() return 990001 end
	function p:getGuid() return 990001 end
	function p:kv() return { scoped = function() return { get = function(_, k) return store[k] end, set = function(_, k, v) store[k] = v end, remove = function(_, k) store[k] = nil end } end } end
	function p:addCondition(c) table.insert(conds, c) end
	function p:removeCondition() end
	function p:feed() end
	function p:addMana() end
	function p:getPosition() return Position(0, 0, 7) end
	function p:sendTextMessage() end
	local hunters = SpireCooking.byId.hunters_roast -- Spiced
	SpireCooking.eat(p, hunters, 1, false)
	SpireTest.eq(SpireCooking.boost(p, "spiced"), C.families.spiced.per[hunters.tier], "a Spiced meal's damage boost")
	SpireTest.eq(SpireCooking.boost(p, "broth"), 0, "and nothing else")
	SpireCooking.eat(p, SpireCooking.byId.boar_roast, 1.5, false) -- Ironskin, Masterwork
	SpireTest.eq(SpireCooking.boost(p, "spiced"), 0, "the next meal replaces it")
	SpireTest.eq(SpireCooking.takenShare(p, COMBAT_PHYSICALDAMAGE), C.families.ironskin.per[1] * 1.5 / 100, "Ironskin takes its share off a hit")
	SpireTest.eq(store.meal.left, C.mealMinutes * 60, "30 minutes of play")
	SpireCooking.eat(p, hunters, 1, true)
	SpireTest.eq(store.meal.left, C.feastMealMinutes * 60, "a feast's meal lasts 60")
	store.meal.left = C.tick
	SpireCooking.active[990001].left = C.tick
	SpireCooking.tick(p)
	SpireTest.eq(store.meal, nil, "the meal ends when its time is up")
	SpireTest.eq(SpireCooking.active[990001], nil, "and its boost goes")
end)

SpireTest.add("cooking: the Hearth, the inn's kitchen and the Spire Manor's dining hall are cooking stations", function()
	SpireTest.eq(SpireCooking.fireNear(WorldPoints.temple_hearthgate, 6) ~= nil, true, "a hearth fire round the Hearthstone")
	SpireTest.eq(SpireCooking.fireAt(Position(1222, 1302, 7)) ~= nil, true, "the oven behind the inn's bar")
	SpireTest.eq(SpireCooking.fireAt(Position(1263, 1300, 7)) ~= nil, true, "the oven in the manor's dining hall")
end)

SpireTest.add("cooking: every house has a cooking station inside (QA1b)", function()
	-- (the engine fills a house's tile list as its tiles are first touched, so look the ovens up by their map points)
	local missing = {}
	for _, h in ipairs(Game.getHouses()) do
		local p = WorldPoints["house_oven_" .. h:getId()]
		local t = p and Tile(p)
		local inside = t and t:getHouse() and t:getHouse():getId() == h:getId()
		-- (99: the Spire Manor, its own dining-hall oven; an inn room has none, QA24: it cooks at the inn's kitchen)
		if not (inside and SpireCooking.fireAt(p)) and h:getId() ~= 99 and SpirePortals.tierOf(h:getId()) ~= "room" then
			table.insert(missing, h:getName())
		end
	end
	SpireTest.eq(table.concat(missing, ", "), "", "houses with no oven inside")
end)
