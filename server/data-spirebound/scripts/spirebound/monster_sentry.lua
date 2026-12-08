-- The sentry habit (tools/balance.py HABITS, round 5 of the Floor 2 walk, 2026-12-08): a sentry holds its post. Pulled
-- more than LEASH tiles from where it spawned, it gives up the chase and walks back; it fights again once home. On
-- Cutthroat Mesa a lone Ranger died twice with 8 Hill Cutthroats on it, followers from posts beyond its screen. Wired by
-- tools/gen_monsters.py HABIT_EVENTS.
SpireSentry = SpireSentry or {}
SpireSentry.LEASH, SpireSentry.HOME = 8, 2
SpireSentry.going = SpireSentry.going or {} -- monster id -> true while it walks back to its post

-- Pure: should a sentry this far from its post (and this far from its target) give up? It keeps fighting a climber who
-- is next to it, so it never turns its back on someone hitting it in its face
function SpireSentry.giveUp(fromPost, targetDist)
	return fromPost > SpireSentry.LEASH and (targetDist or 99) > 1
end

local function step(a, b)
	local dx, dy = b.x - a.x, b.y - a.y
	if math.abs(dx) >= math.abs(dy) then
		return dx > 0 and DIRECTION_EAST or DIRECTION_WEST
	end
	return dy > 0 and DIRECTION_SOUTH or DIRECTION_NORTH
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
	if t and SpireSentry.giveUp(fromPost, td) then
		mon:clearTargetList()
		mon:setIdle(true)
		SpireSentry.going[mon:getId()] = true
	end
	if SpireSentry.going[mon:getId()] then
		if fromPost <= SpireSentry.HOME then
			SpireSentry.going[mon:getId()] = nil
			mon:setIdle(false)
		else
			mon:move(step(here, home))
		end
	end
	return true
end
sentry:register()
