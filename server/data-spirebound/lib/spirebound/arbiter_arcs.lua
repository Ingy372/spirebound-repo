-- The Arbiter, version 2, step 4 (roadmap AI2g; design docs/superpowers/specs/2026-11-29-arbiter-v2-design.md 5.4;
-- Jay's answers Q124 and Q129): story arcs. Jay's 1-5 scale becomes a rising threat players can see coming and stop.
-- Each arc has a threat meter (0-100): ignoring it raises it, answering it lowers it.
--   stage 1 omens (10+), stage 2 stirring (30+: a Frenzy at the arc's ground), stage 3 incursion (55+: elite packs),
--   stage 4 breakout (80+: the held thing marches on Hearthgate; its strength scales to who defends),
--   stage 5 the scar: only if the defence fails, and only with Jay's yes each time (Q124): part of the map is changed
--   for a week until players win it back. Nobody loses a house or items to it.
-- One arc at a time per floor. The two first arcs (Q124): the Breakout and the Blight. Numbers: Claude's call.
-- Pure rules first (tests: scripts/spirebound/tests/test_arbiter_arcs.lua).

local A = SpireArbiter

A.ARC = {
	stages = { 10, 30, 55, 80 }, -- threat where stages 1-4 begin
	growPerHour = 1, -- ignored: +1 an hour (a breakout in about three and a half days)
	killAnswer = 1, -- each kill in the arc's ground: -1
	eliteAnswer = 4, -- each of the arc's elite monsters killed: -4
	beaconAnswer = 10, bountyAnswer = 15,
	gap = 86400, -- a day between arcs
	scarDays = 7, scarKills = 300, -- the scar lasts a week, or until 300 monsters are killed in it
	march = { step = 600, waypoint = 25, stuck = 6 }, -- ms per step; waypoints every 25 tiles; teleport on after 6 failed steps
	-- the most a band allows (design 5.10): 1-3 online small arcs (stage 2 at most), 4-10 up to a small scaled breakout
	bandStage = { personal = 2, small = 4, full = 4, crowd = 4 },
}

-- The arcs: where they stir (ground), what breaks out (leader, escort) and from where
A.ARCS = {
	breakout = { title = "the Breakout", ground = "bramble_run", from = "gate_hound_spawn", leader = "Ruin Sentinel",
		escort = { { "Ruin Archer", 3 }, { "Ruin Sentinel", 2 } },
		omen = "Recorded: the stones of the Stair groan at night. Something held below the labyrinth is testing its chains.",
		stir = "The Bramble Run stirs: whatever the Stair holds is calling the wild things to it.",
		incursion = "Elite packs pour out of the Bramble Run. The thing below the Stair is nearly loose.",
		breakout = "The Breakout: the Stair's warden has broken loose and marches on Hearthgate. Climbers, hold the road.",
		held = "Recorded: the road was held. The Stair's warden has fallen. The Spire is calm again.",
		failed = "Recorded: the warden reached the gates of Hearthgate. The Arbiter will remember this failure." },
	blight = { title = "the Blight", ground = nil, leader = nil, escort = nil, -- the ground (the most ignored one) and its
		-- leader (that ground's own hardest monster) are chosen when the arc starts
		omen = "Recorded: the grass of %s grows grey at the edges. Something is wrong with that ground.",
		stir = "%s twists: its creatures swarm, restless and strange.",
		incursion = "The Blight spreads through %s: elite packs walk its paths.",
		breakout = "The Blight marches out of %s toward Hearthgate. Climbers, meet it on the road.",
		held = "Recorded: the Blight was beaten back on the road. %s heals. The Spire is calm again.",
		failed = "Recorded: the Blight reached the gates of Hearthgate. The Arbiter will remember this failure." },
}

-- Pure: the stage of a threat level (0 = none)
function A.stageOf(threat)
	local s = 0
	for i, at in ipairs(A.ARC.stages) do
		if threat >= at then
			s = i
		end
	end
	return s
end

-- Pure: the most a band lets an arc climb to (as a threat value just under the next stage)
function A.threatCap(bandId)
	local top = A.ARC.bandStage[bandId] or 2
	if top >= 4 then
		return 100
	end
	return A.ARC.stages[top + 1] - 1
end

-- Pure: one tick of the meter. s = { threat, minutes (since the last tick), ignored (nobody in the arc's ground),
-- kills, elites (arc monsters killed), beacons, bounties, cap, speed (fast test servers multiply), answerSpeed }
function A.threatStep(s)
	local t = s.threat or 0
	if s.ignored then
		t = t + A.ARC.growPerHour * (s.minutes or 1) / 60 * (s.speed or 1)
	end
	local answered = (s.kills or 0) * A.ARC.killAnswer + (s.elites or 0) * A.ARC.eliteAnswer + (s.beacons or 0) * A.ARC.beaconAnswer
		+ (s.bounties or 0) * A.ARC.bountyAnswer
	t = t - answered * (s.answerSpeed or 1)
	return math.max(0, math.min(s.cap or 100, t))
end

-- Pure: the breakout's strength from who defends: health times (6 + 4 for each climber online who could defend)
function A.breakoutHealth(baseHealth, defenders)
	return math.floor(baseHealth * (6 + 4 * math.max(1, defenders or 1)))
end

-- Pure: the waypoints of a march from a to b, every `every` tiles (the last one is b)
function A.waypoints(a, b, every)
	local out = {}
	local dx, dy = b.x - a.x, b.y - a.y
	local n = math.max(1, math.ceil(math.max(math.abs(dx), math.abs(dy)) / (every or A.ARC.march.waypoint)))
	for i = 1, n do
		table.insert(out, { x = math.floor(a.x + dx * i / n + 0.5), y = math.floor(a.y + dy * i / n + 0.5), z = b.z })
	end
	return out
end

-- Pure: may an arc start? s = { now, running (an arc on this floor), lastEnded, online, paused }
function A.mayStartArc(s)
	if s.paused then
		return false, "paused"
	end
	if s.running then
		return false, "one arc at a time per floor"
	end
	if (s.online or 0) < 1 then
		return false, "nobody online"
	end
	if s.lastEnded and s.now - s.lastEnded < (s.gap or A.ARC.gap) then
		return false, "a day between arcs"
	end
	return true
end

-- Database ------------------------------------------------------------------------------------------------------
A.TABLES5 = {
	[[CREATE TABLE IF NOT EXISTS `arbiter_arcs` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `floor` TINYINT NOT NULL DEFAULT 1,
		`kind` VARCHAR(16) NOT NULL, `ground` VARCHAR(32) NOT NULL DEFAULT '', `started` INT NOT NULL, `ended` INT NOT NULL DEFAULT 0,
		`threat` DOUBLE NOT NULL DEFAULT 0, `stage` TINYINT NOT NULL DEFAULT 0, `top_stage` TINYINT NOT NULL DEFAULT 0,
		`result` VARCHAR(32) NOT NULL DEFAULT '', KEY (`ended`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]],
}

function A.createTables5()
	for _, sql in ipairs(A.TABLES5) do
		db.query((sql:gsub("%s+", " ")))
	end
end
