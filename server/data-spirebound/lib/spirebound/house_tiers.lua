-- What each house tier has (DESIGN.md 7.6, the table; spec section 3). Read by the house commands (!mannequin,
-- !trophies, !openhouse, !summon, !fortune, !pond, !portal) so every tier follows one table. Tier of a house:
-- SpirePortals.tierOf(houseId), from the map (HouseInfo in world_points.lua).

SpireHouseTier = {
	-- mannequins, trophy stands (0 = the whole gallery), Open House hours and cooldown hours, Summoning Circle
	-- ("sigil" = needs a Boss Sigil, "own" = the manor's own room, no sigil), fish pond, free Fortune Hall license
	T = {
		guest_house = { label = "guest house of Spire Manor", mannequins = 1, stands = 2, open = 2, openCooldown = 24, circle = nil, pond = false, freeLicense = false },
		-- an inn room (QA24, Q20: "cheap rentable rooms in each town's inn that give access to the portal, workshop and
		-- Fortune Hall table"): the portal, the license and the bench, no mannequins, trophy stands or Open House
		room = { label = "inn room", mannequins = 0, stands = -1, open = 0, openCooldown = 24, circle = nil, pond = false, freeLicense = false, room = true },
		house = { label = "house", mannequins = 1, stands = 2, open = 2, openCooldown = 24, circle = nil, pond = false, freeLicense = false },
		mansion = { label = "gold mansion", mannequins = 3, stands = 6, open = 2, openCooldown = 24, circle = "sigil", pond = false, freeLicense = false },
		grand_mansion = { label = "grand gold mansion", mannequins = 3, stands = 6, open = 2, openCooldown = 24, circle = "sigil", pond = false, freeLicense = false, banker = true },
		estate_garden = { label = "garden estate", mannequins = 3, stands = 6, open = 4, openCooldown = 24, circle = "sigil", pond = false, freeLicense = false, mailbox = true },
		estate_town = { label = "town estate", mannequins = 3, stands = 6, open = 4, openCooldown = 24, circle = "sigil", pond = false, freeLicense = false, mailbox = true },
		estate_grand = { label = "grand estate", mannequins = 3, stands = 6, open = 4, openCooldown = 24, circle = "sigil", pond = false, freeLicense = false, mailbox = true },
		manor = { label = "Spire Manor", mannequins = 10, stands = 0, open = 6, openCooldown = 12, circle = "own", pond = true, freeLicense = true, mailbox = true, depot = true },
	},
}

function SpireHouseTier.of(house)
	return SpireHouseTier.T[SpirePortals.tierOf(house:getId())] or SpireHouseTier.T.house
end

function SpireHouseTier.get(tier)
	return SpireHouseTier.T[tier] or SpireHouseTier.T.house
end

-- Pure: may this house open to the public again? Returns ok, hours to wait.
function SpireHouseTier.openAllowed(tier, lastOpened, now)
	local cd = SpireHouseTier.get(tier).openCooldown * 3600
	if lastOpened and now - lastOpened < cd then
		return false, math.ceil((cd - (now - lastOpened)) / 3600)
	end
	return true
end

-- Pure: the trophy lines a house shows: the first `stands` bosses (0 = all)
function SpireHouseTier.onStands(lines, stands)
	if stands < 0 then
		return {} -- an inn room has no stands
	end
	if stands == 0 or #lines <= stands then
		return lines
	end
	local out = {}
	for i = 1, stands do
		out[i] = lines[i]
	end
	table.insert(out, string.format("(%s for a bigger house: this one has %s)",
		SpireWords.count(#lines - stands, "more trophy waits", "more trophies wait"), SpireWords.count(stands, "stand", "stands")))
	return out
end

-- Pure: how !mannequin is used in a house with this many of them
function SpireHouseTier.mannequinHelp(slots)
	if slots < 1 then
		return "This house has no mannequin."
	end
	local which = slots == 1 and "1" or "<1-" .. slots .. ">"
	return "!mannequin save " .. which .. " stores your outfit, !mannequin wear " .. which .. " puts it on."
end

-- The !house window for the house you stand in
function SpireHouseTier.lines(house)
	local tier = SpirePortals.tierOf(house:getId())
	local t = SpireHouseTier.get(tier)
	local floor = SpirePortals.floorAt(house:getExitPosition())
	local out = { house:getName() .. " (" .. t.label .. ")" }
	table.insert(out, string.format("- %d portal%s (!portal)", SpirePortals.count(tier, floor), SpirePortals.count(tier, floor) == 1 and "" or "s"))
	if t.room then
		table.insert(out, "- no mannequin, trophy stands or Open House: rent a house for those")
	else
		table.insert(out, "- " .. SpireWords.count(t.mannequins, "mannequin", "mannequins") .. " (!mannequin)")
		table.insert(out, "- " .. (t.stands == 0 and "a whole trophy gallery" or SpireWords.count(t.stands, "trophy stand", "trophy stands")) .. " (!trophies)")
		table.insert(out, string.format("- Open House for %d hours, every %d hours (!openhouse)", t.open, t.openCooldown))
	end
	if t.circle == "own" then
		table.insert(out, "- its own boss room: !summon <boss>, no sigil needed")
	elseif t.circle == "sigil" then
		table.insert(out, "- a Summoning Circle: !summon <boss> with a Boss Sigil")
	end
	local beds = SpireGarden and SpireGarden.planters(tier) or 0
	if beds > 0 then -- Q186: only the better houses have a garden
		table.insert(out, "- a garden of " .. SpireWords.count(beds, "planter", "planters") .. " (!garden)")
	end
	if t.pond then
		table.insert(out, "- a fish pond, with a fish a day (!pond)")
	end
	if not SpireHouses.FORTUNE_HALL_ENABLED then
		-- FB7: closed this season, so nothing is offered
	elseif t.freeLicense then
		table.insert(out, "- a Fortune Hall license at no cost (!fortune license)")
	else
		table.insert(out, string.format("- a Fortune Hall license for %d gold (!fortune license)", SpireLadder.LICENSE[floor] or SpireLadder.LICENSE[1]))
	end
	if t.mailbox then
		table.insert(out, "- a mailbox")
	end
	if SpirePortals.isPaid(tier) then
		table.insert(out, "- no rent; kept by your account across seasons (shop-bought things only)")
	else
		table.insert(out, string.format("- weekly rent %d gold", house:getRent()))
	end
	table.insert(out, "Every house: a bed and a kitchen oven for cooking at home.")
	return out
end
