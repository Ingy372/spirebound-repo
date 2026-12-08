-- Floor 2's herds (roadmap HL12): small game on the open land. Kinds and numbers: tools/floor2_monsters.py HERDS;
-- places: maps/floor2_herds.py (spawns on the map, named points f2_herd_<i>).
-- The herd animals are shy (they keep away from people, as Floor 1's small game does: runHealth is their full health),
-- and the floor's twist goes one better: when one of a herd is hurt, every animal of its kind close by bolts at once
-- (a burst of speed for a few seconds) and the hurt one calls the alarm. Cheap: it runs only when a herd animal is hit.
SpireHerds = SpireHerds or { bolting = {} }
local H = SpireHerds
H.KINDS = { ["Highland Roe"] = "The roe bound away, white tails up!", ["Fell Wether"] = "The flock scatters, bleating!",
	["Heath Grouse"] = "The covey bursts up with a whirr of wings!",
	-- HL10: the Fell Pony herds (one per coat), the ones The First Saddle gentles (lib/spirebound/mounts.lua)
	["Dun Fell Pony"] = "The ponies wheel and gallop off, manes up!", ["Grulla Fell Pony"] = "The ponies wheel and gallop off, manes up!",
	["Red Dun Fell Pony"] = "The ponies wheel and gallop off, manes up!" }
H.RANGE = 7          -- herd mates this close bolt with the one that is hurt
H.BURST = 220        -- speed added while bolting
H.BOLT_MS = 6000     -- how long a bolt lasts
H.ALARM_MS = 4000    -- the alarm is called at most this often per herd animal
H.alarmAt = H.alarmAt or {}

-- Pure: the ids among `near` ({ { id, name, x, y, z, master } }) that bolt when the one at `hurt` is hit
function H.mates(hurt, near, range)
	local out = {}
	for _, c in ipairs(near) do
		if c.name == hurt.name and not c.master and c.z == hurt.z
			and math.max(math.abs(c.x - hurt.x), math.abs(c.y - hurt.y)) <= range then
			table.insert(out, c.id)
		end
	end
	return out
end

-- One animal bolts: a burst of speed for BOLT_MS, never stacked. Returns true if it started bolting now.
function H.bolt(monster)
	local id = monster:getId()
	if H.bolting[id] then
		return false
	end
	H.bolting[id] = true
	monster:changeSpeed(H.BURST)
	addEvent(function(cid)
		H.calm(cid)
	end, H.BOLT_MS, id)
	return true
end

function H.calm(cid)
	if not H.bolting[cid] then
		return
	end
	H.bolting[cid] = nil
	local c = Creature(cid)
	if c then
		c:changeSpeed(-H.BURST)
	end
end

-- The herd of `hurt` bolts. Returns how many animals started bolting.
function H.startle(hurt)
	local p = hurt:getPosition()
	local near = {}
	for _, c in ipairs(Game.getSpectators(p, false, false, H.RANGE, H.RANGE, H.RANGE, H.RANGE)) do
		if c:isMonster() then
			local q = c:getPosition()
			table.insert(near, { id = c:getId(), name = c:getName(), x = q.x, y = q.y, z = q.z, master = c:getMaster() ~= nil })
		end
	end
	local n = 0
	for _, id in ipairs(H.mates({ name = hurt:getName(), x = p.x, y = p.y, z = p.z }, near, H.RANGE)) do
		local c = Monster(id)
		if c and H.bolt(c) then
			n = n + 1
		end
	end
	local now = os.mtime and os.mtime() or os.time() * 1000
	if n > 0 and (H.alarmAt[hurt:getId()] or 0) <= now then
		H.alarmAt[hurt:getId()] = now + H.ALARM_MS
		hurt:say(H.KINDS[hurt:getName()] or "The herd bolts!", TALKTYPE_MONSTER_SAY)
	end
	local herd = SpireMounts and SpireMounts.herdOfName(hurt:getName())
	if herd then -- HL10: whoever was gentling this pony herd sees it bolt (progress kept)
		SpireMounts.onPonyBolt(herd, p)
	end
	return n
end

local bolt = CreatureEvent("SpireHerdBolt")
function bolt.onHealthChange(creature, attacker, primaryDamage, primaryType, secondaryDamage, secondaryType, origin)
	if creature and creature:isMonster() and H.KINDS[creature:getName()] and primaryType ~= COMBAT_HEALING
		and math.abs(primaryDamage) + math.abs(secondaryDamage) > 0 then
		pcall(H.startle, creature)
	end
	return primaryDamage, primaryType, secondaryDamage, secondaryType
end
bolt:register()

local gone = CreatureEvent("SpireHerdGone")
function gone.onDeath(creature)
	H.bolting[creature:getId()] = nil
	H.alarmAt[creature:getId()] = nil
	return true
end
gone:register()
