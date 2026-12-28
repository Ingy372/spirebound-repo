-- Spirebound in-game test runner.
-- Tests register with SpireTest.add(name, fn). On startup every test runs
-- once; each prints "[SPIRETEST] PASS <name>" or "[SPIRETEST] FAIL <name>: why".
-- tools/test_boot.sh fails the build on any FAIL.
-- (SpireTest.add / SpireTest.eq live in lib/spirebound/test_api.lua so they load first.)

-- (2026-12-28, from a Beacon fire that was paid for and never lit) the kv store keeps a table either as a list counted
-- from 1 or as a table of words: numbers with a gap come back as words, and a list with words beside it loses the words.
-- While the tests run, every save is looked at, and one that would not come back as it went in fails the build.
local lossy = {}
local function lossyAt(t, path, depth)
	if type(t) ~= "table" or depth > 8 then
		return nil
	end
	local n = #t
	for k, v in pairs(t) do
		local listed = type(k) == "number" and k >= 1 and k <= n and k % 1 == 0
		if (n > 0 and not listed) or (n == 0 and type(k) == "number") then
			return path .. "[" .. tostring(k) .. "]"
		end
		local inner = lossyAt(v, path .. "." .. tostring(k), depth + 1)
		if inner then
			return inner
		end
	end
	return nil
end

local function watchSaves()
	for _, class in ipairs({ kv, KV }) do
		local set = class.set
		class.set = function(...)
			local args = { ... }
			local n = select("#", ...)
			local at = lossyAt(args[n], tostring(args[n - 1]), 0)
			if at and not lossy[at] then
				lossy[at] = debug.traceback("", 2):match("[^\n]*spirebound[^\n]*") or "?"
			end
			return set(...)
		end
	end
end

local runner = GlobalEvent("SpireTestRunner")
function runner.onStartup()
	-- Only on test boots (tools/test_boot.sh sets SPIRE_TESTS=1); never on a server people play on.
	if os.getenv("SPIRE_TESTS") ~= "1" then
		return true
	end
	local waited = 0
	local function run()
		local late = SpireTest.notReady()
		if #late > 0 and waited < SpireTest.WAIT_LIMIT then
			waited = waited + 250
			addEvent(run, 250)
			return
		end
		if #late > 0 then
			logger.info("[SPIRETEST] FAIL test setup: still not ready after {} ms: {}", waited, table.concat(late, ", "))
		end
		local pass, fail = 0, 0
		watchSaves()
		for _, t in ipairs(SpireTest.tests) do
			local ok, err = pcall(t.fn)
			if ok then
				pass = pass + 1
				logger.info("[SPIRETEST] PASS {}", t.name)
			else
				fail = fail + 1
				logger.info("[SPIRETEST] FAIL {}: {}", t.name, tostring(err))
			end
		end
		if next(lossy) then
			fail = fail + 1
			for at, where in pairs(lossy) do
				logger.info("[SPIRETEST] FAIL saves: {} would not come back as it was saved ({})", at, where)
			end
		else
			pass = pass + 1
			logger.info("[SPIRETEST] PASS saves: everything the tests saved comes back as it went in")
		end
		logger.info("[SPIRETEST] done: {} passed, {} failed", pass, fail)
	end
	addEvent(run, 1000) -- then waits for SpireTest.waitFor's setups (lib/spirebound/test_api.lua)
end
runner:register()
