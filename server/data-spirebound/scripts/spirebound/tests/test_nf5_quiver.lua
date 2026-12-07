-- NF5: ammunition bought from a shop lands in the backpack; it then goes on into the worn quiver (checked in the
-- client 2026-12-07: 30 arrows from Fletcher Tamsin and 30 from Quartermaster Bryn landed in the bag).
local HERE = WorldPoints.temple_hearthgate

SpireTest.add("NF5: bought arrows move from the backpack into the quiver", function()
	local bag = Game.createItem(2854, 1, HERE)
	local quiver = Game.createItem(SpireQuiver.ID, 1, HERE)
	SpireTest.eq(bag ~= nil and quiver ~= nil and quiver:isContainer(), true, "a backpack and a quiver")
	bag:addItem(3447, 30)
	bag:addItem(3447, 30)
	bag:addItem(3031, 10) -- gold stays where it is
	local moved = SpireQuiver.stowFrom(bag, quiver, 3447)
	SpireTest.eq(moved, 60, "all 60 arrows moved")
	local inQuiver = 0
	for _, it in ipairs(quiver:getItems(true)) do
		if it:getId() == 3447 then inQuiver = inQuiver + it:getCount() end
	end
	SpireTest.eq(inQuiver, 60, "the quiver holds them")
	local left = 0
	for _, it in ipairs(bag:getItems(true)) do
		if it:getId() == 3447 then left = left + it:getCount() end
	end
	SpireTest.eq(left, 0, "none left in the backpack")
	SpireTest.eq(SpireQuiver.sellWrapped, true, "every shop's sale passes through the quiver check")
	SpireTest.eq(SpireQuiver.AMMO[3446], true, "bolts too")
	bag:remove()
	quiver:remove()
end)
