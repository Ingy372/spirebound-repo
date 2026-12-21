-- QA23: who counts as active for a party's task and quest kills (lib/spirebound/progress.lua SpireProgress.fairSharers):
-- a player is active when they (or their summon) attack something, or heal someone (progression.lua's healing guard
-- notes that: the engine asks this callback only about attacks), as the engine's shared experience counts it. One time
-- stamp per player; forgotten when they leave the game.
local active = EventCallback("SpirePartyActive")
function active.creatureOnTargetCombat(creature, target)
	local p = creature and (creature:getPlayer() or (creature:getMaster() and creature:getMaster():getPlayer()))
	if p and target and target ~= creature then
		SpireProgress.activeAt[p:getId()] = os.time()
	end
	return RETURNVALUE_NOERROR
end
active:register()

if SpireCleanup then
	SpireCleanup.add(function(pid) SpireProgress.activeAt[pid] = nil end)
end
