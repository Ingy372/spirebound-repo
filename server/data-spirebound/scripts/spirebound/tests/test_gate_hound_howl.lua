-- MW1: the Gate Hound's howl spares a tile a pillar hides from it (scripts/spirebound/bosses_floor1.lua
-- SpireBoss.howlTiles), so the hall's pillars matter in the fight.
SpireTest.add("Gate Hound: the howl's ring spares the tiles behind a pillar", function()
	local c = Position(100, 100, 7)
	SpireTest.eq(#SpireBoss.howlTiles(c, function() return true end), 16, "open ground: the whole ring of 16 tiles")
	local behind = function(from, to) return not (to.x == from.x + 2 and to.y == from.y) end
	local ring = SpireBoss.howlTiles(c, behind)
	SpireTest.eq(#ring, 15, "one tile hidden: 15 struck")
	for _, p in ipairs(ring) do
		SpireTest.eq(p.x == 102 and p.y == 100, false, "the hidden tile is spared")
	end
	-- in the real hall, with the real tile: a pillar beside the hound's spawn shelters the tile behind it
	local s = WorldPoints.gate_hound_spawn
	SpireTest.eq(s ~= nil, true, "the hound's spawn point is on the map")
	local spot = Position(s.x + 1, s.y, s.z)
	local shelter = Position(s.x + 2, s.y, s.z)
	local function struck(pos)
		for _, p in ipairs(SpireBoss.howlTiles(Position(s.x, s.y, s.z))) do
			if p.x == pos.x and p.y == pos.y then
				return true
			end
		end
		return false
	end
	SpireTest.eq(struck(shelter), true, "with nothing in the way the tile two east is struck")
	local pillar = Game.createItem(2152, 1, spot) -- the dungeon pillar (maps/dungeon.py PILLAR)
	SpireTest.eq(pillar ~= nil, true, "a pillar stands beside the spawn for the test")
	local hidden = not struck(shelter)
	if pillar then
		pillar:remove()
	end
	SpireTest.eq(hidden, true, "behind the pillar the tile is spared")
end)
