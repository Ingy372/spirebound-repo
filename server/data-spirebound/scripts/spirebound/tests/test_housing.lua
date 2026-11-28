-- The housing ladder (DESIGN.md 7.3-7.6; docs/superpowers/specs/2026-11-28-housing-design.md).

SpireTest.add("housing: the ladder's prices come from the balance tool", function()
	local f = SpireLadder.FEES[1]
	SpireTest.eq(table.concat(f, ","), "550,1700,6700,17900,33500", "Floor 1 portal moves: 15 min, 45 min, 3 h, 8 h, 15 h of income")
	SpireTest.eq(SpireLadder.GRADES[1].mansion.buy, 140000, "Floor 1 gold mansion")
	SpireTest.eq(SpireLadder.GRADES[1].mansion.rent, 10500, "its weekly rent")
	SpireTest.eq(SpireLadder.GRADES[1].grand_mansion.buy, 260000, "Floor 1 grand gold mansion")
	SpireTest.eq(SpireLadder.GRADES[1].grand_mansion.rent, 17500, "its weekly rent")
	SpireTest.eq(SpireLadder.LICENSE[1], 17900, "Fortune Hall license: 8 hours of Floor 1 income")
	SpireTest.eq(SpireLadder.FEES[10][1] > SpireLadder.FEES[2][1], true, "higher floors cost more")
	SpireTest.eq(SpireShop.get("spire_manor").price, 5500, "the Floor 1 manor")
	SpireTest.eq(SpireShop.get("estate_rosewater").price, 1500, "a garden estate")
	SpireTest.eq(SpireShop.get("estate_ashcourt").price, 3000, "a town estate")
	SpireTest.eq(SpireShop.get("estate_highcrest").price, 5000, "the grand estate")
	SpireTest.eq(SpireShop.SHOP_HOUSES["Highcrest Estate"], "estate_grand", "!buyhouse refuses estates")
end)
