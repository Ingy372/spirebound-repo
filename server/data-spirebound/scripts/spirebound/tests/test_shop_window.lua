-- Roadmap SH2: the Spire Shop window's rules (scripts/spirebound/shop_window.lua). The real path through the client is
-- tools/autopilot.py shop_window; through real packets, tools/loadtest.py review --only SH2.

local function fakePlayer(acc, sex)
	local store = {}
	return {
		getAccountId = function() return acc end,
		getSex = function() return sex end,
		getId = function() return 0x10000000 + acc end,
		getName = function() return "Window Tester" end,
		getOutfit = function() return { lookType = 128, lookHead = 1, lookBody = 2, lookLegs = 3, lookFeet = 4, lookAddons = 0 } end,
		kv = function() return { scoped = function() return { get = function(_, k) return store[k] end, set = function(_, k, v) store[k] = v end } end } end,
	}
end

SpireTest.add("shop window: Q165's mounts built on Tibia frames are never in the shop", function()
	local N = SpireShop.NEVER_IN_SHOP
	for _, m in ipairs(SpireMountData.MOUNTS) do
		if N.keys[m.key] then
			SpireTest.eq(N.mountIds[m.id], true, m.key .. "'s mount id is kept out")
			SpireTest.eq(N.looks[m.look], true, m.key .. "'s picture is kept out")
		end
	end
	for _, key in ipairs({ "chime_hart", "hornwater_steer", "grazer_yearling" }) do
		SpireTest.eq(N.keys[key], true, key .. " is on the never-in-shop list (Jay, Q165)")
	end
	for _, e in ipairs(SpireShop.catalog) do
		SpireTest.eq(e.mountId == nil or not N.mountIds[e.mountId], true, e.id .. " does not sell a Q165 mount")
		local pv = SpireShop.PREVIEW[e.id]
		SpireTest.eq(not (pv and pv.mount and N.looks[pv.mount]), true, e.id .. " does not show a Q165 mount")
		local name = e.name:lower()
		for _, word in ipairs({ "chime hart", "hornwater steer", "grazer yearling", "crowned calf" }) do
			SpireTest.eq(name:find(word, 1, true), nil, e.id .. " is not a " .. word)
		end
	end
	SpireTest.eq(SpireShop.inWindow({ id = "x", kind = "mount", mountId = 6, name = "x" }, 1), false, "a mount with a Q165 id stays out")
	SpireTest.eq(SpireShop.inWindow({ id = "x", kind = "outfit", playtestOnly = true, name = "x" }, 1), false, "playtest-only stays out")
end)

SpireTest.add("shop window: categories, pictures, one honest line, buy and try-on per item", function()
	local p = fakePlayer(990771, 1)
	local seen, cats = {}, {}
	for _, c in ipairs(SpireShop.CATEGORIES) do
		local msg = SpireShopWindow.build(p, c.id, 1000000)
		SpireTest.eq(msg.t, "shopwin", "a window message")
		for _, row in ipairs(msg.items) do
			if msg.cat == c.id then
				seen[row.id] = true
				SpireTest.eq(type(row.label) == "string" and #row.label > 0 and not row.label:find("\n"), true, row.id .. ": one line")
				SpireTest.eq(type(row.pic) == "table" and next(row.pic) ~= nil, true, row.id .. ": a picture")
				if row.given then SpireTest.eq(row.buy, false, row.id .. ": given, never bought") end
			end
		end
		for _, x in ipairs(msg.cats) do cats[x.id] = x.n end
	end
	for _, e in ipairs(SpireShop.catalog) do
		if SpireShop.inWindow(e, SpireSeason.current()) then
			SpireTest.eq(seen[e.id], true, e.id .. " is in a category")
		end
	end
	SpireTest.eq(cats.outfits, 9, "nine outfits (the Snowman Suit joined on 26 December)")
	SpireTest.eq((cats.mounts or 0) >= 8, true, "five mounts and three tack sets")
	local duelist = SpireShopWindow.row(p, SpireShop.get("outfit_gilded_duelist"), 1000000)
	SpireTest.eq(duelist.pic.outfit, 132, "a man previews the Duelist's placeholder look")
	SpireTest.eq(SpireShopWindow.row(fakePlayer(990772, 0), SpireShop.get("outfit_gilded_duelist"), 1000000).pic.outfit, 140, "a woman hers")
	SpireTest.eq(duelist.placeholder and duelist.tryon, "yes", "a placeholder outfit can be tried on")
	SpireTest.eq(SpireShopWindow.row(p, SpireShop.get("mount_emberstag"), 1000000).pic.mount, 372, "a mount previews as a ride")
	SpireTest.eq(SpireShopWindow.row(p, SpireShop.get("aura_snow"), 1000000).tryon, "no", "an aura has nothing to wear yet")
	SpireTest.eq(SpireShopWindow.row(p, SpireShop.get("piece_study_globe"), 1000000).pic.item ~= nil, true, "a house piece shows its item")
end)

SpireTest.add("shop window: try-on only in town, once a day per item", function()
	local e = SpireShop.get("outfit_ashen_knight")
	SpireTest.eq((SpireShop.tryOnCheck(e, "town", nil, 1000)), true, "in town, first time")
	SpireTest.eq((SpireShop.tryOnCheck(e, "guarded", nil, 1000)), false, "not outside town")
	SpireTest.eq((SpireShop.tryOnCheck(e, "town", 1000, 1000 + 3600)), false, "not twice a day")
	SpireTest.eq((SpireShop.tryOnCheck(e, "town", 1000, 1000 + 24 * 3600)), true, "again the next day")
	SpireTest.eq((SpireShop.tryOnCheck(SpireShop.get("staff_cook"), "town", nil, 1000)), false, "staff cannot be tried on")
	SpireTest.eq(SpireShop.TRYON.SECONDS, 300, "five minutes")
end)

SpireTest.add("shop window: shut for players; staff may look round while it is shut, and can never buy", function()
	local wasOn, send, buy = SpireShop.ENABLED, SpireClient.send, SpireShop.buy
	local sent, bought, told = {}, 0, {}
	SpireShop.ENABLED = false
	SpireClient.send = function(_, msg) sent[#sent + 1] = msg end
	SpireShop.buy = function() bought = bought + 1 return true end
	local function person(access)
		local p = fakePlayer(990772, 1)
		p.getGroup = function() return { getAccess = function() return access end } end
		p.sendTextMessage = function(_, _, text) told[#told + 1] = text end
		p.sendCancelMessage = p.sendTextMessage
		return p
	end
	local item = SpireShop.catalog[1].id
	local ok, err = pcall(function()
		SpireShopWindow.handle(person(false), '{"t":"shopwin","a":"open"}')
		SpireTest.eq(#sent, 1, "one answer to a player")
		SpireTest.eq(sent[1].t, "shopwinclose", "shut for a player")
		sent = {}
		SpireShopWindow.handle(person(true), '{"t":"shopwin","a":"open"}')
		SpireTest.eq(sent[1].t, "shopwin", "staff see the window")
		SpireTest.eq(sent[1].note:find("Look only", 1, true), 1, "and it says so")
		for _, row in ipairs(sent[1].items) do SpireTest.eq(row.buy, false, row.id .. ": no buy button") end
		SpireShopWindow.handle(person(true), '{"t":"shopwin","a":"buy","id":"' .. item .. '"}')
		SpireTest.eq(bought, 0, "a forced buy buys nothing")
	end)
	SpireShop.ENABLED, SpireClient.send, SpireShop.buy = wasOn, send, buy
	if not ok then error(err, 0) end
end)
