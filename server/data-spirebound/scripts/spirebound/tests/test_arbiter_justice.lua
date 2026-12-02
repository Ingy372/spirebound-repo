-- The Arbiter, version 2, step 5 (roadmap AI2h): standing, the ward, the justice ladder, roll call, tripwires. The
-- played check (a predator guild climbing the ladder through real kills, a bot missing roll call, a tripwire) is
-- tools/arbiter/arbiter_play.py justice.

local A = SpireArbiter

SpireTest.add("arbiter v2: standing titles, the ward and the ladder", function()
	SpireTest.eq(A.standingTitle(55), "Honoured by the Arbiter", "55: honoured")
	SpireTest.eq(A.standingTitle(25), "Trusted of the Arbiter", "25: trusted")
	SpireTest.eq(A.standingTitle(0), nil, "0: no title")
	SpireTest.eq(A.standingTitle(-20), "Marked by the Arbiter", "-20: marked")
	SpireTest.eq(A.STANDING.preyed < 0 and A.STANDING.helped > 0, true, "preying costs standing, helping earns it")
	local t = 1000000
	SpireTest.eq(A.wardDue({ t - 100 }, t), false, "one preying death: no ward yet")
	SpireTest.eq(A.wardDue({ t - 500, t - 100 }, t), true, "the second in a day: the ward")
	SpireTest.eq(A.wardDue({ t - 90000, t - 100 }, t), false, "not if the first was yesterday")
	SpireTest.eq(A.nextStep(nil, t), 1, "first offence: warning and bounty")
	SpireTest.eq(A.nextStep({ step = 1, lastAt = t - 3 * 86400 }, t), 2, "again within a week: the Hunt")
	SpireTest.eq(A.nextStep({ step = 2, lastAt = t - 3600 }, t), 3, "a third time: the Warden-Mage")
	SpireTest.eq(A.nextStep({ step = 3, lastAt = t - 3600 }, t), 3, "and it stays there")
	SpireTest.eq(A.nextStep({ step = 2, lastAt = t - 8 * 86400 }, t), 1, "a clean week: back to a warning")
	SpireTest.eq(A.bountyFor(40), 2000, "a bounty of 50 gold a level")
	SpireTest.eq(A.bountyFor(400), A.JUSTICE.bountyMax, "never more than the cap")
end)

SpireTest.add("arbiter v2: roll call and tripwires", function()
	local t = 2000000
	local rec = { huntStart = t - 3 * 3600, lastKill = t - 30 }
	SpireTest.eq(A.rollcallDue(rec, t, nil), true, "three unbroken hours of killing: a roll call")
	SpireTest.eq(A.rollcallDue({ huntStart = t - 3600, lastKill = t - 30 }, t, nil), false, "one hour: not yet")
	SpireTest.eq(A.rollcallDue({ huntStart = t - 3 * 3600, lastKill = t - 900 }, t, nil), false, "resting: no")
	SpireTest.eq(A.rollcallDue(rec, t, t - 600), false, "not twice in half an hour")
	SpireTest.eq(#A.tripwires(500, 3000, 1), 0, "an ordinary minute sets nothing off")
	local hits = A.tripwires(500000, 10, 1)
	SpireTest.eq(#hits == 1 and hits[1].kind, "gold", "half a million gold in a minute: the gold tripwire")
	SpireTest.eq(#A.tripwires(10, 5000000, 2), 1, "five million experience in two minutes: the experience tripwire")
	SpireTest.eq(select(2, A.rungOf("holds")), "watch", "trading holds only alert at first (Q131)")
	SpireTest.eq(select(2, A.rungOf("rollcall")), "act", "the roll-call cut is automatic (Q131)")
end)

SpireTest.add("arbiter v2: standing and alerts in the database; the Warden-Mage exists", function()
	A.createTables6()
	db.query("DELETE FROM `arbiter_standing` WHERE `guid` = 990003")
	A.changeStanding(990003, "Standing Test", 3, "defended the gate")
	SpireTest.eq(A.changeStanding(990003, "Standing Test", -5, "preyed"), -2, "3 - 5 = -2")
	db.query("DELETE FROM `arbiter_standing` WHERE `guid` = 990003")
	db.query("DELETE FROM `arbiter_standing_log` WHERE `guid` = 990003")
	A.alert("test", 0, "Nobody", "a test alert")
	local q = db.storeQuery("SELECT `evidence` FROM `arbiter_alerts` WHERE `kind` = 'test' ORDER BY `id` DESC LIMIT 1")
	SpireTest.eq(q and Result.getString(q, "evidence"), "a test alert", "an alert is stored for the report")
	if q then
		Result.free(q)
	end
	db.query("DELETE FROM `arbiter_alerts` WHERE `kind` = 'test'")
	local spot = WorldPoints.camp_wolf_copse
	local m = Game.createMonster("Warden-Mage", Position(spot.x, spot.y, spot.z), true, true)
	SpireTest.eq(m ~= nil and m:getName(), "Warden-Mage", "the Warden-Mage can be sent")
	if m then
		m:remove()
	end
end)
