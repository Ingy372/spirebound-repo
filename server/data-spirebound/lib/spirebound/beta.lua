-- The friends' beta (roadmap BT3, 2026-12-22). ONE switch: SpireBeta.ON. While it is on, every login reads the beta
-- welcome line (scripts/spirebound/beta.lua) and the Stair Camp's bar is 1,200 points instead of 2,400 (Q141: "If the
-- friends test has only two or three players, I'd set it to 1,200 for that weekend"). Off at public launch.
-- A test copy can switch it without an edit: SPIRE_BETA=1 (on) or SPIRE_BETA=0 (off) in the server's environment.
SpireBeta = SpireBeta or {}

SpireBeta.ON = false                 -- the switch: true for the friends' weekend, false at public launch
SpireBeta.WIPE_DATE = nil            -- the day everything is wiped, as friends should read it (e.g. "Monday 5 January");
                                     -- nil: "when the beta ends"
SpireBeta.CAMP_TARGET = 1200         -- the Stair Camp's bar while the beta is on (a GM's /camp target still wins)
SpireBeta.PLAY_HOURS = nil          -- (BT6) the play hours friends read on the website and the download page, e.g.
                                     -- "Friday 6 pm to Sunday 11 pm"; nil: "whenever Jay's PC is on". Read by
                                     -- tools/login_server.py, so it is written on one line in double quotes

local env = os.getenv("SPIRE_BETA")
if env == "1" then
	SpireBeta.ON = true
elseif env == "0" then
	SpireBeta.ON = false
end
-- BT1: a server with the test commands loaded (SPIRE_DEV=1) is never a beta, whatever the switch says
SpireBeta.refusedForDev = false
if SpireBeta.ON and os.getenv("SPIRE_DEV") == "1" then
	SpireBeta.ON = false
	SpireBeta.refusedForDev = true
	logger.warn("[Spirebound] the beta switch is on but SPIRE_DEV=1 (test commands loaded): beta refused, the switch is off")
end
if SpireBeta.ON then
	logger.info("[Spirebound] the friends' beta is on (welcome line, Stair Camp bar {})", SpireBeta.CAMP_TARGET)
end
if os.getenv("SPIRE_BETA_WIPE") and os.getenv("SPIRE_BETA_WIPE") ~= "" then
	SpireBeta.WIPE_DATE = os.getenv("SPIRE_BETA_WIPE")
end

-- Pure: the welcome line for a wipe date (nil: no date set yet)
function SpireBeta.welcome(date)
	local when = date and ("on " .. date) or "when the beta ends"
	return "Welcome to the Spirebound beta! Everything here is wiped " .. when
		.. ". Say !rules to read the rules, and !report bug, <what happened> to tell us about a bug."
end

function SpireBeta.on()
	return SpireBeta.ON == true
end
