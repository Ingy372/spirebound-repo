-- The sentry and colony habits (tools/balance.py HABITS, round 5 of the Floor 2 walk, 2026-12-08): a sentry holds its post. Pulled
-- more than LEASH tiles from where it spawned, it gives up the chase and walks back; it fights again once home. On
-- Cutthroat Mesa a lone Ranger died twice with 8 Hill Cutthroats on it, followers from posts beyond its screen. Wired by
-- tools/gen_monsters.py HABIT_EVENTS.
SpireSentry = SpireSentry or {}
SpireSentry.LEASH = 8

-- Pure: should a sentry this far from its post (and this far from its target) give up? It keeps fighting a climber who
-- is next to it, so it never turns its back on someone hitting it in its face
function SpireSentry.giveUp(fromPost, targetDist)
	return fromPost > SpireSentry.LEASH and (targetDist or 99) > 1
end

local sentry = CreatureEvent("SpireSentry")
function sentry.onThink(creature, interval)
	local mon = creature:getMonster()
	if not mon or mon:getMaster() then
		return true
	end
	local home = mon:getSpawnPosition()
	if not home or home.z ~= mon:getPosition().z then
		return true
	end
	local here = mon:getPosition()
	local fromPost = math.max(math.abs(here.x - home.x), math.abs(here.y - home.y))
	local t = mon:getTarget()
	local td = t and math.max(math.abs(t:getPosition().x - here.x), math.abs(t:getPosition().y - here.y)) or nil
	-- round 6 (2026-12-08): it slips back to its post at once, in a puff of dust. Tried first and failed in the client:
	-- putting it to sleep (an idle monster stops thinking and woke again with the climber in view) and clearing its
	-- target list while it walked home (the engine puts a climber back on the list each time the climber moves, so the
	-- same Cutthroat gave up at 9, then 10, then 12 tiles, a second apart)
	if t and SpireSentry.giveUp(fromPost, td) then
		-- (Monster:clearTargetList is not in this engine's Lua: every earlier try stopped there with a script error, so
		-- the leash never acted; only the methods this engine has, each checked before use)
		if mon.removeTarget then mon:removeTarget(t) end
		if mon.setFollowCreature then mon:setFollowCreature(nil) end
		if mon.setTarget then mon:setTarget(nil) end
		-- its own spawn tile may be taken (round 6: the first try left it chasing), so the free tile nearest its post
		for r = 0, 2 do
			local done = false
			for dx = -r, r do
				for dy = -r, r do
					local p = Position(home.x + dx, home.y + dy, home.z)
					local tile = (math.max(math.abs(dx), math.abs(dy)) == r) and Tile(p)
					if not done and tile and tile:isWalkable(false, false, false, false, true) and not tile:getTopCreature() then
						here:sendMagicEffect(CONST_ME_POFF)
						mon:teleportTo(p)
						p:sendMagicEffect(CONST_ME_POFF)
						done = true
					end
				end
			end
			if done then break end
		end
		logger.info("[sentry] {} gave up a chase {} tiles from its post: {}", mon:getName(), fromPost,
			mon:getPosition() ~= here and "back at its post" or "no free tile, still out")
	end
	return true
end
sentry:register()
