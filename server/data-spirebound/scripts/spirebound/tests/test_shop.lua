-- Roadmap 7.2 and SH1: the shop never sells power and nothing in it can be gambled
SpireTest.add("shop: closed by default; every entry of every kind is a cosmetic with no combat or progress field", function()
	SpireTest.eq(SpireShop.ENABLED, false, "shop closed until launch")
	local seen, kinds = {}, {}
	for _, e in ipairs(SpireShop.catalog) do
		if seen[e.id] then error("duplicate id " .. e.id) end
		seen[e.id] = true
		kinds[e.kind] = true
		if not SpireShop.KINDS[e.kind] then error(e.id .. ": kind " .. tostring(e.kind) .. " is not allowed in the shop") end
		if not e.id:match("^[%l%d_]+$") then error(e.id .. ": ids are lower-case letters, digits and _ (players type them)") end
		for _, f in ipairs(SpireShop.POWER_FIELDS) do
			if e[f] ~= nil then error(e.id .. " carries '" .. f .. "': shop items must never give power") end
		end
		if e.given then
			if e.price ~= nil then error(e.id .. ": a supporter reward is given, never sold (no price)") end
			SpireTest.eq((SpireShop.canBuy(10 ^ 9, e)), false, e.id .. " cannot be bought")
		elseif not e.price or e.price <= 0 then
			error(e.id .. ": needs a price")
		end
		if e.item then
			if SpireShop.isGold(e.item) then error(e.id .. " sells gold") end
			local it = ItemType(e.item)
			if not it or it:getId() == 0 or not it:isPickupable() then error(e.id .. ": not a real takeable item") end
			for _, m in ipairs({ "getAttack", "getDefense", "getArmor", "getExtraDefense" }) do
				if it[m] and (it[m](it) or 0) ~= 0 then
					error(string.format("%s has %s = %s: shop items must never have combat stats", e.id, m, tostring(it[m](it))))
				end
			end
			if it:getWeaponType() ~= 0 then error(e.id .. " is a weapon or shield") end
		end
		if e.kind == "seasonal" and not e.season then error(e.id .. ": a seasonal piece names its season") end
		SpireTest.eq(type(SpireShop.label(e)) == "string" and #SpireShop.label(e) > 0, true, e.id .. " has an honest label")
	end
	for kind in pairs(SpireShop.KINDS) do
		SpireTest.eq(kinds[kind], true, "the catalogue has at least one " .. kind)
	end
	SpireTest.eq(SpireShop.get("outfit_hearth_cloak"), nil, "the old placeholder Hearth Cloak is gone")
	SpireTest.eq(SpireShop.get("outfit_tower_mantle"), nil, "the old placeholder Tower Mantle is gone")
	SpireTest.eq(SpireShop.isShopItem(SpireShop.TOKEN_ITEM), true, "the token is a shop item")
	SpireTest.eq(SpireShop.isShopItem(3031), false, "gold is not a shop item")
	SpireTest.eq(ItemType(SpireShop.TOKEN_ITEM):getName(), "Spire token", "the token has its own name")
	local first = SpireShop.get("outfit_gilded_duelist")
	SpireTest.eq((SpireShop.canBuy(10, first)), false, "too poor")
	SpireTest.eq((SpireShop.canBuy(1500, first)), true, "can afford")
end)

SpireTest.add("shop: no house staff member can bank, store, buy or sell", function()
	local n = 0
	for _, e in ipairs(SpireShop.catalog) do
		if e.kind == "staff" then
			n = n + 1
			SpireTest.eq(type(e.does) == "table" and #e.does > 0, true, e.id .. " says what it does")
			for _, d in ipairs(e.does) do
				if not SpireShop.STAFF_MAY[d] then error(e.id .. " may '" .. d .. "': staff are company and comfort only") end
				for _, bad in ipairs(SpireShop.STAFF_NEVER) do
					if d:lower():find(bad, 1, true) then error(e.id .. " would " .. d .. ": no staff banks, stores or trades") end
				end
			end
			for k in pairs(e) do
				for _, bad in ipairs(SpireShop.STAFF_NEVER) do
					if k:lower() == bad then error(e.id .. " carries '" .. k .. "'") end
				end
			end
			local said = SpireShop.label(e):lower()
			for _, word in ipairs({ "bank", "depot", "sells", "buys loot", "stores" }) do
				if said:find(word, 1, true) then error(e.id .. "'s label promises '" .. word .. "'") end
			end
		end
	end
	SpireTest.eq(n >= 5, true, "the Cook, Doorkeeper, Bard, Gardener and livery are in the catalogue")
end)

SpireTest.add("shop: the approved prices, sets at about 25% off, the season's set at 20% off", function()
	local want = { outfit_gilded_duelist = 1500, outfit_ashen_knight = 2000, outfit_starweaver = 2000,
		outfit_frostpelt_hunter = 1500, outfit_brasswright = 1500, outfit_masquerade = 1200, outfit_lanternbearer = 1200,
		outfit_spire_regent = 2500, mount_emberstag = 2500, mount_moonpelt_wolf = 2000, mount_brass_strider = 2500,
		mount_glacier_ram = 2000, mount_royal_charger = 3000, tack_parade = 600, trail_ink = 400, finisher_glass = 600,
		levelup_pillar = 400, namecolour_amber = 300, frame_gilt = 300, emblem_star = 200, profile_dawn = 300,
		set_hearthside = 600, set_scholars_study = 800, set_hunters_lodge = 800, set_regents_hall = 1200,
		set_moon_garden = 1000, set_music_room = 900, mannequin = 150, trophy_stand = 100, room_style = 200, aquarium = 600,
		fish_plaque = 150, pet_cat = 500, staff_cook = 800, staff_doorkeeper = 500, staff_bard = 600, staff_gardener = 500,
		staff_livery = 300, staff_outfit_cook = 200, service_name_change = 500, service_change_sex = 300,
		service_new_face = 200, service_character_slot = 800, service_depot_chest = 400, service_guild_name = 800,
		service_house_move = 500, mastery_respec = 500, starter_set = 300, memorial_epitaph = 200, memorial_candles = 200,
		memorial_statue = 1500, guild_banner = 800, guild_emblems = 300, guild_castle_skin = 2000, rod_glowing = 400,
		bobber_star = 200, spire_manor = 5500, spire_manor_2 = 8500, estate_rosewater = 1500, estate_ashcourt = 3000,
		estate_highcrest = 5000 }
	for id, price in pairs(want) do
		SpireTest.eq(SpireShop.get(id) and SpireShop.get(id).price, price, id)
	end
	for _, e in ipairs(SpireShop.catalog) do
		if e.kind == "wings" then SpireTest.eq(e.price >= 1000 and e.price <= 1500, true, e.id .. " in 1,000-1,500") end
		if e.kind == "aura" then SpireTest.eq(e.price >= 600 and e.price <= 800, true, e.id .. " in 600-800") end
		if e.kind == "furniture" and e.set then SpireTest.eq(e.price >= 30 and e.price <= 150, true, e.id .. " in 30-150") end
		if e.kind == "memorial" and e.id:match("^grave_") then SpireTest.eq(e.price >= 300 and e.price <= 600, true, e.id) end
		if e.kind == "set" then
			local off = 1 - e.price / SpireShop.setFullPrice(e)
			SpireTest.eq(off > 0.2 and off < 0.3, true, e.id .. " is about 25% off its pieces (" .. math.floor(off * 100) .. "%)")
		end
	end
	local b = SpireShop.get("fa_bundle")
	local full = 0
	for _, id in ipairs(b.bundle) do
		full = full + SpireShop.get(id).price
		SpireTest.eq(SpireShop.get(id).season, 1, id .. " is season 1's")
	end
	SpireTest.eq(b.price, math.floor(full * 0.8), "the First Ascent set together at 20% off")
	local shares, sum = SpireShop.bundleShares(b), 0
	for _, v in pairs(shares) do sum = sum + v end
	SpireTest.eq(sum <= b.price, true, "a bundle's pieces never return more than it cost")
	SpireTest.eq((SpireShop.canBuy(10 ^ 6, SpireShop.get("fa_outfit"), 2)), false, "season 1's set is not sold in season 2")
	SpireTest.eq((SpireShop.canBuy(10 ^ 6, SpireShop.get("fa_outfit"), 1)), true, "it is sold in season 1")
	SpireTest.eq(#SpireShop.PACKS, 5, "five coin packs (data only)")
	SpireTest.eq(SpireShop.PACKS[4].coins, 5500, "the Coffer buys exactly Floor 1's manor")
	-- the launch set (spec 7): 4 outfits, 2 mounts, 3 tack, 3 wings, 4 auras, 3 trails, 3 finishers, 2 level-ups, 3 sets
	local launch = {}
	for _, e in ipairs(SpireShop.catalog) do
		if e.launch then
			local k = e.kind == "effect" and e.slot or e.kind
			launch[k] = (launch[k] or 0) + 1
		end
	end
	SpireTest.eq(table.concat({ launch.outfit, launch.mount, launch.tack, launch.wings, launch.aura, launch.trail,
		launch.finisher, launch.levelup, launch.set }, ","), "4,2,3,3,4,3,3,2,3", "the launch set")
end)

SpireTest.add("shop: tokens are returned within 72 hours by the payer only, opened once; pieces come back each season", function()
	local now = 1000000
	local rec = { entry = "wings_raven", payer = 7, holder = 8, price = 1000, boughtAt = now - 3600, state = "sealed" }
	SpireTest.eq((SpireShop.returnCheck(rec, 7, now)), true, "the payer returns it inside 72 hours")
	SpireTest.eq((SpireShop.returnCheck(rec, 8, now)), false, "the account holding it after a trade cannot cash it in")
	SpireTest.eq((SpireShop.returnCheck(rec, 7, now + 72 * 3600)), false, "not after 72 hours")
	rec.state = "opened"
	SpireTest.eq((SpireShop.returnCheck(rec, 7, now)), false, "not once opened")
	SpireTest.eq((SpireShop.openCheck(rec)), false, "opened only once")
	SpireTest.eq((SpireShop.openCheck({ state = "sealed" })), true, "a sealed token opens")
	SpireTest.eq((SpireShop.openCheck({ state = "replaced" })), false, "a replaced token is dead")
	SpireTest.eq((SpireShop.openCheck(nil)), false, "an unknown token does not open")
	SpireTest.eq(SpireShop.isLook(SpireShop.get("fa_streamer")), true, "a seasonal trail is a look")
	SpireTest.eq(SpireShop.isPiece(SpireShop.get("fa_flag")), true, "the summit flag is a house piece")
	SpireTest.eq(SpireShop.isLook(SpireShop.get("staff_cook")), false, "staff are not tokens")
	local back = SpireShop.toRedeliver({ piece_hearth_armchair = 2, fa_flag = 1, wings_raven = 1, set_hearthside = 1 }, 1, 2)
	local got = {}
	for _, r in ipairs(back) do got[r.entry.id] = r.count end
	SpireTest.eq(got.piece_hearth_armchair, 2, "pieces come back, as many as were bought")
	SpireTest.eq(got.fa_flag, 1, "the season's house piece comes back too")
	SpireTest.eq(got.wings_raven, nil, "looks are not items: they live on the account")
	SpireTest.eq(#SpireShop.toRedeliver({ piece_hearth_armchair = 2 }, 2, 2), 0, "nothing twice in one season")
	SpireTest.eq(SpireShop.cleanNote("  Happy   climbing! <b>"), "Happy climbing! b", "a note keeps plain words only")
	SpireTest.eq(#SpireShop.cleanNote(string.rep("a", 200)), SpireShop.NOTE_MAX, "a note is short")
	SpireTest.eq(SpireShop.cleanNote("   "), nil, "an empty note is none")
end)

-- Gear progression spec 4.9: starter gear that Floor 1 weapons outgrow, and the shop-only Mastery Respec
SpireTest.add("shop: the starter set is outclassed by the Floor 1 weapon at tier 2", function()
	local set = SpireShop.get("starter_set")
	SpireTest.eq(set ~= nil and set.kind, "gear", "the starter set is in the catalog")
	for voc = 1, 4 do
		local s = SpireGearData.shop[voc]
		SpireTest.eq(SpireGear.power({ shop = true, vocation = voc }) < SpireGear.power({ floor = 1, tier = 2, fam = 0 }), true,
			"vocation " .. voc .. ": shop weapon below a tier 2 Floor 1 weapon")
		SpireTest.eq(SpireGear.def(s.weapon.id).shop, true, "vocation " .. voc .. ": shop weapon cannot be upgraded")
	end
	local respec = SpireShop.get("mastery_respec")
	SpireTest.eq(respec ~= nil and respec.kind, "respec", "the respec is in the catalog")
	SpireTest.eq(respec.item, SpireShop.RESPEC_ITEM, "it is the respec scroll")
	SpireTest.eq(ItemType(SpireShop.RESPEC_ITEM):getName(), "Mastery Respec Scroll", "with its own name")
end)

SpireTest.add("shop: the respec scroll comes from the shop and nowhere else", function()
	local id = SpireShop.RESPEC_ITEM
	for _, mt in pairs(Game.getMonsterTypes()) do
		for _, l in ipairs(mt:getLoot()) do
			if l.itemId == id then
				error(mt:getName() .. " drops the respec scroll")
			end
		end
	end
	for _, q in ipairs(SpireQuests.list) do
		for _, it in ipairs(q.reward.items or {}) do
			SpireTest.eq(it[1] ~= id, true, q.id .. " does not reward it")
		end
	end
	for _, s in ipairs(SpireSecrets.list) do
		if type(s.reward) == "table" then
			for _, it in ipairs(s.reward.items or {}) do
				SpireTest.eq(it[1] ~= id, true, s.id .. " does not reward it")
			end
		end
	end
end)
