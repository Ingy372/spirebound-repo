-- Spirebound in-game test runner.
-- Tests register with SpireTest.add(name, fn). On startup every test runs
-- once; each prints "[SPIRETEST] PASS <name>" or "[SPIRETEST] FAIL <name>: why".
-- tools/test_boot.sh fails the build on any FAIL.
-- (SpireTest.add / SpireTest.eq live in lib/spirebound/test_api.lua so they load first.)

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
		logger.info("[SPIRETEST] done: {} passed, {} failed", pass, fail)
	end
	addEvent(run, 1000) -- then waits for SpireTest.waitFor's setups (lib/spirebound/test_api.lua)
end
runner:register()
