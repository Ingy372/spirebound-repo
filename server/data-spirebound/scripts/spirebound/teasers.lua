-- Floor 1 teasers in the game (roadmap FU2; rules in lib/spirebound/teasers.lua): the rare drops go into the body of
-- their source monster's kill.
local drop = EventCallback("SpireTeaserDrop")
function drop.monsterOnDropLoot(monster, corpse)
	SpireTeasers.onDrop(monster, corpse)
end
drop:register()
