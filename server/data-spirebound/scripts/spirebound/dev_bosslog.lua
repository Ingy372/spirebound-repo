-- Boss health log for test fights (PL2, 2026-12-22): every 5 seconds, each boss whose fight has started writes one
-- line to the server log: its health, phase, the headcount the enrage counts and whether the enrage is on. The raid test
-- server (tools/raid_server.sh) sets SPIRE_BOSSLOG=1; tools/raid_play.py phases reads the lines, so a fight's numbers
-- per phase (time in each, health lost a minute) come from the server, not from what a client happened to see.
-- Never on the live server: it needs SPIRE_DEV=1 and SPIRE_BOSSLOG=1, which only test servers set.
if os.getenv("SPIRE_DEV") ~= "1" or os.getenv("SPIRE_BOSSLOG") ~= "1" then
	return
end

local bosslog = GlobalEvent("SpireDevBossLog")
function bosslog.onThink(interval)
	if not SpireBoss or not SpireBoss.fights then
		return true
	end
	local now = os.time()
	for id, state in pairs(SpireBoss.fights) do
		local c = Creature(id)
		if c and state.started then
			local mult = SpireBoss.enrageMultiplier and SpireBoss.enrageMultiplier(state, now) or 1
			local p = c:getPosition()
			logger.info("[bosslog] {} hp={} max={} pct={} phase={} fight_s={} headcount={} enrage={} at={},{},{}", c:getName(),
				c:getHealth(), c:getMaxHealth(), math.floor(100 * c:getHealth() / c:getMaxHealth()), state.phase or 1,
				now - state.started, state.headcount or 0, string.format("%.2f", mult), p.x, p.y, p.z)
		end
	end
	return true
end
bosslog:interval(5000)
bosslog:register()
