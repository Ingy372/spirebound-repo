-- The Arbiter, version 2, step 4 (roadmap AI2g): story arcs. The played check (an ignored arc marching on Hearthgate,
-- an answered one falling back to calm) is tools/arbiter/arbiter_play.py arcs.

local A = SpireArbiter

SpireTest.add("arbiter v2: the threat meter and the stages", function()
	SpireTest.eq(A.stageOf(0), 0, "no threat: no stage")
	SpireTest.eq(A.stageOf(12), 1, "12: omens")
	SpireTest.eq(A.stageOf(40), 2, "40: stirring")
	SpireTest.eq(A.stageOf(60), 3, "60: incursion")
	SpireTest.eq(A.stageOf(85), 4, "85: breakout")
	SpireTest.eq(A.threatStep({ threat = 10, minutes = 60, ignored = true }), 11, "an hour ignored: +1")
	SpireTest.eq(A.threatStep({ threat = 10, minutes = 60, ignored = false }), 10, "someone is there: it doesn't grow")
	SpireTest.eq(A.threatStep({ threat = 30, minutes = 1, kills = 5, elites = 2 }), 17, "5 kills and 2 elites answer 13")
	SpireTest.eq(A.threatStep({ threat = 5, minutes = 1, beacons = 1 }), 0, "a lit Beacon answers 10, never below 0")
	SpireTest.eq(A.threatCap("personal"), 54, "one to three climbers: never past stirring")
	SpireTest.eq(A.threatStep({ threat = 54, minutes = 600, ignored = true, cap = A.threatCap("personal") }), 54, "and the cap holds")
	SpireTest.eq(A.threatCap("small"), 100, "four to ten: up to a small scaled breakout")
	SpireTest.eq(A.breakoutHealth(300, 1), 3000, "one defender: ten times its health")
	SpireTest.eq(A.breakoutHealth(300, 6), 9000, "six defenders: thirty times")
	local w = A.waypoints({ x = 100, y = 100, z = 7 }, { x = 100, y = 200, z = 7 }, 25)
	SpireTest.eq(#w, 4, "a hundred tiles: four waypoints")
	SpireTest.eq(w[4].y, 200, "the last is the goal")
	SpireTest.eq((A.mayStartArc({ now = 1000, running = true, online = 3 })), false, "one arc at a time per floor")
	SpireTest.eq((A.mayStartArc({ now = 100000, lastEnded = 99000, online = 3 })), false, "a day between arcs")
	SpireTest.eq((A.mayStartArc({ now = 200000, lastEnded = 99000, online = 3 })), true, "then a new one may begin")
	SpireTest.eq(A.moodFor(A.stageOf(85) * 20 + 10), "Wrathful", "a breakout is a wrathful Spire")
end)

SpireTest.add("arbiter v2: an arc in the game: stages, the breakout's strength, the scar waits for Jay", function()
	A.createTables5()
	local saved = A.arc
	A.arc = nil
	local a = A.startArc("breakout", nil, 0)
	SpireTest.eq(a ~= nil and a.ground, "bramble_run", "the Breakout stirs the Bramble Run")
	SpireTest.eq((A.startArc("blight", "boar_meadow", 0)), nil, "a second arc is refused")
	SpireTest.eq(A.mood(), "Calm", "threat 0: Calm")
	a.threat = 60
	SpireTest.eq(A.mood(), "Restless", "threat 60: Restless")
	local edge = A.townEdge(WorldPoints.gate_hound_spawn)
	SpireTest.eq(SpirePvP.zoneAt(edge), "town", "the march ends at Hearthgate's edge: " .. edge.x .. "," .. edge.y)
	SpireTest.eq(edge.y < WorldPoints.temple_hearthgate.y, true, "north of the temple, on the way from the Stair")
	A.endArc("test", "")
	SpireTest.eq(A.arc, nil, "ended")
	SpireTest.eq(select(2, A.rungOf("scars")), "suggest", "a scar is only a suggestion until Jay says yes")
	db.query("DELETE FROM `arbiter_arcs` WHERE `result` = 'test'")
	A.setState("arc_last_ended", "")
	A.arc = saved
end)
