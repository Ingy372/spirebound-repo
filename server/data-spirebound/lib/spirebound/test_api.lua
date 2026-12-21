-- Test registration helpers. Lives in lib/ so it always loads before any test script,
-- whatever order the filesystem lists the script folders in.
SpireTest = SpireTest or { tests = {} }

function SpireTest.add(name, fn)
	table.insert(SpireTest.tests, { name = name, fn = fn })
end

-- Something a test needs to have happened before the runner starts, e.g. a monster killed at startup whose death the
-- engine finishes on its next creature check, up to a second or more later (scripts/spirebound/test_runner.lua waits until
-- every one says ready, at most WAIT_LIMIT ms). Without it the runner's fixed one-second start raced those deaths: the
-- teaser test's Burrow Mole was "still present after death" now and then, and its Bandit Crossbowman and Field Shardling,
-- still alive, added one to Smugglers' Ridge's count and stood in Shard Fields' quiet gate (2026-12-21).
SpireTest.waits = SpireTest.waits or {}
SpireTest.WAIT_LIMIT = 20000
function SpireTest.waitFor(name, ready)
	table.insert(SpireTest.waits, { name = name, ready = ready })
end

-- Pure: the names of the waits that are not ready yet
function SpireTest.notReady()
	local out = {}
	for _, w in ipairs(SpireTest.waits) do
		local ok, r = pcall(w.ready)
		if not (ok and r) then
			table.insert(out, w.name)
		end
	end
	return out
end

-- total gold value of the coins in a container (for tests of rewards paid into the backpack)
function SpireTest.coinValue(container)
	local n = 0
	for _, it in ipairs(container:getItems(true) or {}) do
		local v = ({ [3031] = 1, [3035] = 100, [3043] = 10000 })[it:getId()]
		if v then
			n = n + v * it:getCount()
		end
	end
	return n
end

function SpireTest.eq(actual, expected, what)
	if actual ~= expected then
		error(string.format("%s: expected %s, got %s", what or "value", tostring(expected), tostring(actual)), 2)
	end
end
