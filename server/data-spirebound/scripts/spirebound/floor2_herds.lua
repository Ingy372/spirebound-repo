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

-- NR15 (2026-12-21): grazing Fell Ponies make way for people. A night tester leading its pony home was boxed in
-- against rocks by ponies of three herds for ten minutes. Once a second, a free pony (not led, not bolting) standing
-- next to a player steps to a free tile further away, when that player is not gentling the pony's own herd (they need
-- it close for the oat cakes) or has two free tiles round them or fewer (hemmed in). It stays within the oat cake's
-- reach (two tiles), so a pony that steps aside can still be offered a cake. (creature:move skips the engine's own
-- tile checks, so openTile below makes them.)
H.GIVE_WAY_MS = 1000
H.HEMMED = 2 -- a player with this many free tiles round them or fewer is hemmed in
H.DIRS = {
	{ 0, -1, DIRECTION_NORTH }, { 1, 0, DIRECTION_EAST }, { 0, 1, DIRECTION_SOUTH }, { -1, 0, DIRECTION_WEST },
	{ 1, -1, DIRECTION_NORTHEAST }, { 1, 1, DIRECTION_SOUTHEAST }, { -1, 1, DIRECTION_SOUTHWEST }, { -1, -1, DIRECTION_NORTHWEST },
}

-- Pure: the directions a pony at `pony` ({x, y}) may step in to make way for the player at `me` ({x, y}), best first:
-- only steps that end two tiles from the player, onto a tile `free(x, y)` allows; straight steps before diagonal ones.
function H.giveWay(pony, me, free)
	local out = {}
	for i, d in ipairs(H.DIRS) do
		local x, y = pony.x + d[1], pony.y + d[2]
		if math.max(math.abs(x - me.x), math.abs(y - me.y)) >= 2 and free(x, y) then
			table.insert(out, { dir = d[3], rank = (i <= 4 and 0 or 1) })
		end
	end
	table.sort(out, function(a, b)
		return a.rank < b.rank
	end)
	local dirs = {}
	for _, o in ipairs(out) do
		table.insert(dirs, o.dir)
	end
	return dirs
end

-- Pure: should a pony of `herd` make way for this player? `s` is the player's First Saddle state, `freeTiles` how
-- many free tiles stand round the player.
function H.shouldGiveWay(herd, s, freeTiles)
	if freeTiles <= H.HEMMED then
		return true
	end
	return not (s and s.stage == "herd" and s.herd == herd)
end

local function openTile(p)
	local t = Tile(p)
	return t and t:getGround() and not t:hasFlag(TILESTATE_BLOCKSOLID) and not t:hasFlag(TILESTATE_BLOCKPATH)
		and not t:hasFlag(TILESTATE_PROTECTIONZONE)		and not t:hasFlag(TILESTATE_FLOORCHANGE) and not t:getTopCreature() and true or false
end

local function freeRound(pos)
	local n = 0
	for _, d in ipairs(H.DIRS) do
		if openTile(Position(pos.x + d[1], pos.y + d[2], pos.z)) then
			n = n + 1
		end
	end
	return n
end

-- One player: the free ponies next to them step aside. Returns how many stepped (for the tests).
function H.makeWay(player)
	local me = player:getPosition()
	local moved, freeTiles, s = 0, nil, nil
	for _, c in ipairs(Game.getSpectators(me, false, false, 1, 1, 1, 1)) do
		local herd = c:isMonster() and not c:getMaster() and not H.bolting[c:getId()] and SpireMounts
			and SpireMounts.herdOfName(c:getName())
		if herd then
			freeTiles = freeTiles or freeRound(me)
			s = s or (SpireMounts.saddle and SpireMounts.saddle(player)) or false
			if H.shouldGiveWay(herd, s or nil, freeTiles) then
				local cp = c:getPosition()
				for _, dir in ipairs(H.giveWay(cp, me, function(x, y) return openTile(Position(x, y, cp.z)) end)) do
					if c:move(dir) == RETURNVALUE_NOERROR then
						moved = moved + 1
						break
					end
				end
			end
		end
	end
	if moved > 0 then
		H.madeWay[player:getId()] = (H.madeWay[player:getId()] or 0) + moved
	end
	return moved
end
H.madeWay = H.madeWay or {} -- player id -> ponies that have stepped aside for them (read by the tests)

local giveWay = GlobalEvent("SpireHerdGiveWay")
function giveWay.onThink(interval)
	for _, p in ipairs(Game.getPlayers()) do
		if not p:getGroup():getAccess() then
			pcall(H.makeWay, p)
		end
	end
	return true
end
giveWay:interval(H.GIVE_WAY_MS)
giveWay:register()
