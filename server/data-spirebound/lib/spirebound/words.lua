-- Small helpers for the words of a line, so that English reads right: one or several of a thing ("1 hour", "2 hours"),
-- a plural name ("Ember wings are"), and on a road but in a field. Every form has its own row for Portuguese and Spanish
-- (tools/i18n_commands.py, tools/i18n_windows.py).
SpireWords = {}

-- Pure: "1 hour" / "3 hours". one, many = the words after the number.
function SpireWords.count(n, one, many)
	return n == 1 and ("1 " .. one) or (n .. " " .. many)
end

-- Pure: a wait in hours and minutes: "2 hours 1 minute"
function SpireWords.wait(seconds)
	return SpireWords.count(math.floor(seconds / 3600), "hour", "hours") .. " "
		.. SpireWords.count(math.floor(seconds % 3600 / 60), "minute", "minutes")
end

-- Pure: is this name a plural ("Ember wings", "Festival ribbons (for a mount you tamed)")? Names with "a", "an" or
-- "the" in front are one thing, and only the words before " of " or ":" count ("Trail of sparks" is one trail).
function SpireWords.isMany(name)
	local low = name:lower()
	if low:find("^an? ") or low:find("^the ") then
		return false
	end
	low = low:gsub("%s*%b()", ""):gsub(" of .*$", ""):gsub(":.*$", "")
	return low:find("s$") ~= nil and low:find("ss$") == nil
end

-- Pure: a place with its small word: "on The Bandit Road", "in Wolf Copse"
function SpireWords.at(title)
	return (title:find("Road$") and "on " or "in ") .. title
end
