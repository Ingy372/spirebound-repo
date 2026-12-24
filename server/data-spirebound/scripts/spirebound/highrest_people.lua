-- Highrest's people in their places (roadmap HL5). The map spawns the ones it always had (world/spirebound-npc.xml,
-- renamed by tools/mapgen.py); the rest stand at the spots the town kept for them (f2_npc_*) or near their trade
-- (the Ropewalk, the Wool Hall, a market stall, the winch, the herders' camp), put there at start-up like
-- Hearthgate's townsfolk (scripts/spirebound/townlife.lua), so the map file does not change.
local HR = SpireHighrest
HR.placed = HR.placed or {}
HR.people = HR.people or {}

-- is this person already standing near there (a map spawn, or a script reload)?
local function present(name, pos)
	for _, c in ipairs(Game.getSpectators(pos, false, false, 8, 8, 6, 6)) do
		if c:isNpc() and c:getName() == name then
			return c
		end
	end
end

function HR.placePeople()
	for name, p in pairs(HR.PEOPLE) do
		if not p.map then
			local pos
			if p.point then
				pos = WorldPoints[p.point]
			else
				local c = p.nearPoint and WorldPoints[p.nearPoint] or (p.near and Position(p.near[1], p.near[2], p.near[3]))
				pos = c and HR.spotNear and HR.spotNear(c, p.radius or 4, p.inTown, p.indoor)
			end
			if not pos then
				logger.warn("[highrest] no place for {}", name)
			elseif not present(name, pos) then
				local npc = Game.createNpc(name, pos, false, true)
				if npc then
					npc:setMasterPos(pos) -- (2026-12-24) its walk radius is counted from here (townlife.lua says why)
					HR.placed[name] = pos
					logger.info("[highrest] {} at {}, {}, {}", name, pos.x, pos.y, pos.z)
				else
					logger.warn("[highrest] could not put {} at {}, {}, {}", name, pos.x, pos.y, pos.z)
				end
			end
		end
	end
end

local startup = GlobalEvent("SpireHighrestPeople")
function startup.onStartup()
	if WorldPoints.f2_temple then
		HR.placePeople()
	end
	return true
end
startup:register()
