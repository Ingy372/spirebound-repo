-- Moderation basics (roadmap R14, REVIEW section 4): !report, GM mute, a log of every GM action, a chat filter for
-- English, Portuguese and Spanish, the rules in game and a written punishment ladder (docs/RULES.md, the website).

SpireMod = SpireMod or {}

-- Words the public channels refuse (whole words, any case). Add to this list freely; Q23 decides who moderates.
SpireMod.BLOCKED = {
	-- en
	"fuck", "fucking", "fucker", "motherfucker", "cunt", "whore", "retard", "retarded", "faggot",
	-- pt
	"caralho", "porra", "puta", "puto", "viado", "arrombado", "buceta", "fdp",
	-- es
	"puta", "pendejo", "pendeja", "cabron", "cabrón", "gilipollas", "maricon", "maricón", "hijueputa",
}
local BLOCK = {}
for _, w in ipairs(SpireMod.BLOCKED) do
	BLOCK[w] = true
end

-- Pure: does a chat line contain a blocked word? Letters swapped for look-alike digits count too (f4gg0t...).
function SpireMod.blocked(text)
	local t = (text or ""):lower():gsub("[0@]", "o"):gsub("1", "i"):gsub("3", "e"):gsub("4", "a"):gsub("5", "s"):gsub("%$", "s")
	for word in t:gmatch("[%a\128-\255]+") do
		if BLOCK[word] then
			return true, word
		end
	end
	return false
end

-- The punishment ladder (also in docs/RULES.md and on the website). Each step is the usual answer to a repeat.
SpireMod.LADDER = {
	"1. A warning from a gamemaster.",
	"2. A mute: 1 hour, then 24 hours, then 7 days.",
	"3. A ban of the character: 1 day, then 7 days.",
	"4. A ban of the account: 30 days.",
	"5. A permanent ban. Cheating with third-party bots, selling accounts or gold for money, or abusing a bug for gain skips straight to step 3 or 5.",
}
SpireMod.RULES = {
	"Spirebound rules, in short:",
	"- Be decent in public chat: no slurs, no threats, no spam. The chat filter blocks the worst words in English, Portuguese and Spanish.",
	"- Player killing is part of the game where the zones allow it; hunting newcomers again and again is not, and the skull and bounty rules punish it.",
	"- Only the cavebot built into the Spirebound client is allowed. Third-party bots and macros are cheating.",
	"- Bugs: report them with !report, never use them for gain.",
	"- No selling characters, items or gold for real money.",
	"- Report a player: say !report <name>, <what happened>. A gamemaster reads every report.",
	"",
	"What happens to rule breakers:",
}

function SpireMod.rulesText()
	local lines = {}
	for _, l in ipairs(SpireMod.RULES) do
		table.insert(lines, l)
	end
	for _, l in ipairs(SpireMod.LADDER) do
		table.insert(lines, l)
	end
	return table.concat(lines, "\n")
end

-- Every GM action is logged: kept in the database (last 500) and in the server log
function SpireMod.log(gmName, action, target, detail)
	local store = kv.scoped("spirebound-gmlog")
	local list = store:get("entries") or {}
	table.insert(list, { t = os.time(), gm = gmName, action = action, target = target or "", detail = detail or "" })
	while #list > 500 do
		table.remove(list, 1)
	end
	store:set("entries", list)
	logger.info("[Spirebound] GM {} {} {} {}", gmName, action, target or "", detail or "")
end

function SpireMod.recentLog(n)
	local list = kv.scoped("spirebound-gmlog"):get("entries") or {}
	local out = {}
	for i = math.max(1, #list - (n or 20) + 1), #list do
		table.insert(out, list[i])
	end
	return out
end

-- Reports from players: kept until a GM clears them
-- CR5 exploit review: one player could say !report thousands of times. Every report rewrote the whole open list
-- (slower each time) and flashed on every gamemaster's screen. Now: at most REPORT_PER_HOUR reports an hour, one a
-- minute, and the open list keeps the newest REPORT_KEEP.
SpireMod.REPORT_PER_HOUR = 5
SpireMod.REPORT_GAP = 60
SpireMod.REPORT_KEEP = 300

-- Pure: may a player with these earlier report times report now? Returns ok, the times to keep, why
function SpireMod.reportAllowed(times, now)
	local kept = {}
	for _, t in ipairs(times or {}) do
		if now - t < 3600 then
			table.insert(kept, t)
		end
	end
	if #kept > 0 and now - kept[#kept] < SpireMod.REPORT_GAP then
		return false, kept, "One report a minute, please. Gamemasters read every one."
	end
	if #kept >= SpireMod.REPORT_PER_HOUR then
		return false, kept, "You have sent " .. SpireMod.REPORT_PER_HOUR .. " reports this hour. Please wait before sending more."
	end
	table.insert(kept, now)
	return true, kept
end

-- PL14: every report has a number and a state: open (just sent), answered (a GM wrote back), closed (dealt with).
-- The list stays under the key "open" (its old name; tools/beta_reports.py reads it), closed ones included.
SpireMod.STATES = { open = "open", answered = "answered", closed = "closed" }

local function reportStore()
	return kv.scoped("spirebound-reports")
end

-- old reports (before PL14) have no number or state: they get them the first time the list is read
local function normalized(list, store)
	local changed, top = false, store:get("next") or 0
	for i, r in ipairs(list) do
		if not r.id then
			r.id, changed = math.max(top, 0) + i, true
		end
		if not r.state then
			r.state, changed = "open", true
		end
		top = math.max(top, r.id)
	end
	if changed then
		store:set("open", list)
		store:set("next", top)
	end
	return list
end

function SpireMod.addReport(from, about, text)
	local store = reportStore()
	local list = normalized(store:get("open") or {}, store)
	local id = (store:get("next") or 0) + 1
	store:set("next", id)
	table.insert(list, { id = id, t = os.time(), from = from, about = about, text = text, state = "open" })
	while #list > SpireMod.REPORT_KEEP do
		table.remove(list, 1)
	end
	store:set("open", list)
	return id
end

function SpireMod.reports()
	local store = reportStore()
	return normalized(store:get("open") or {}, store)
end

-- Pure: the reports a GM still has to deal with (open and answered), oldest first
function SpireMod.pending(list)
	local out = {}
	for _, r in ipairs(list or {}) do
		if r.state ~= "closed" then
			table.insert(out, r)
		end
	end
	return out
end

-- answer or close one report by its number: returns the report, or nil and why
local function change(id, fn)
	local store = reportStore()
	local list = normalized(store:get("open") or {}, store)
	for _, r in ipairs(list) do
		if r.id == id then
			local ok, why = fn(r)
			if ok == false then
				return nil, why
			end
			store:set("open", list)
			return r
		end
	end
	return nil, "There is no report #" .. tostring(id) .. " (say /reports for the list)."
end

function SpireMod.answerReport(id, gm, text)
	return change(id, function(r)
		if r.state == "closed" then
			return false, "Report #" .. id .. " is closed already."
		end
		r.state, r.answer, r.by, r.answeredAt = "answered", text, gm, os.time()
	end)
end

function SpireMod.closeReport(id, gm)
	return change(id, function(r)
		if r.state == "closed" then
			return false, "Report #" .. id .. " is closed already."
		end
		r.state, r.closedBy, r.closedAt = "closed", gm, os.time()
	end)
end

-- "/reports answer 12, ..." or "/reports answer Mira Vale, ...": a number, or a player's newest report still open
function SpireMod.reportNumber(who)
	who = (who or ""):match("^%s*(.-)%s*$")
	if who:match("^%d+$") then
		return tonumber(who)
	end
	local list = SpireMod.pending(SpireMod.reports())
	for i = #list, 1, -1 do
		if (list[i].from or ""):lower() == who:lower() then
			return list[i].id
		end
	end
	return nil
end

-- a GM's answer for a player who is offline waits here until the next login
function SpireMod.queueAnswer(name, text)
	local store = kv.scoped("spirebound-answers")
	local key = name:lower()
	local list = store:get(key) or {}
	table.insert(list, text)
	store:set(key, list)
end

function SpireMod.takeAnswers(name)
	local store = kv.scoped("spirebound-answers")
	local key = name:lower()
	local list = store:get(key) or {}
	if #list > 0 then
		store:set(key, {})
	end
	return list
end

-- Pure: the line a player reads when a GM answers
function SpireMod.answerText(id, gm, text)
	return string.format("A gamemaster (%s) answered your report #%d: %s", gm, id, text)
end

-- PL14: bans follow the ladder in docs/RULES.md: the character for 1 day, then 7 days; the account for 30 days; the
-- account for good. Nothing else can be typed, and a reason is required (the player reads it, the GM log keeps it).
SpireMod.BAN_STEPS = {
	["1d"] = { days = 1, kind = "character" },
	["7d"] = { days = 7, kind = "character" },
	["30d"] = { days = 30, kind = "account" },
	["forever"] = { kind = "account" },
}
local BAN_ALIASES = { ["1"] = "1d", ["7"] = "7d", ["30"] = "30d", permanent = "forever", perm = "forever" }
SpireMod.FOREVER = 100 * 365 * 86400   -- "for good": a hundred years
SpireMod.BAN_USAGE = "Say: /ban <name>, <1d | 7d | 30d | forever>, <reason>. 1d and 7d ban the character, 30d and forever "
	.. "the whole account (the ladder in docs/RULES.md). /unban <name> lifts both."

-- Pure: "/ban <name>, <length>, <reason>" -> name, length, reason; or nil and why
function SpireMod.parseBan(param)
	local name, len, reason = (param or ""):match("^%s*([^,]-)%s*,%s*([^,]-)%s*,%s*(.-)%s*$")
	if not name or name == "" then
		return nil, SpireMod.BAN_USAGE
	end
	len = len:lower():gsub("%s+", "")
	len = BAN_ALIASES[len] or len
	if not SpireMod.BAN_STEPS[len] then
		return nil, "The length must be a step of the ladder: 1d or 7d (the character), 30d or forever (the account)."
	end
	if #reason < 3 then
		return nil, "Give a reason: the player reads it and the GM log keeps it."
	end
	return name:sub(1, 30), len, reason:sub(1, 200)
end

-- Pure: when a ban of this length, given now, ends
function SpireMod.banEnds(len, now)
	local step = SpireMod.BAN_STEPS[len]
	return now + (step.days and step.days * 86400 or SpireMod.FOREVER)
end

-- Pure: the line a banned player reads
function SpireMod.banText(kind, ends, reason, now)
	local whom = kind == "account" and "Your account" or "This character"
	local untilText = (ends - now > 50 * 365 * 86400) and "for good" or ("until " .. os.date("%d %b %Y %H:%M", ends))
	return string.format("%s is banned %s. Reason: %s. The rules are on the website and in !rules.", whom, untilText, reason)
end

-- character bans (the account's other characters can still play), by name
function SpireMod.charBan(name, now)
	local b = kv.scoped("spirebound-bans"):get((name or ""):lower())
	if b and b.ends and b.ends > (now or os.time()) then
		return b
	end
	return nil
end

function SpireMod.setCharBan(name, ends, reason, gm)
	kv.scoped("spirebound-bans"):set(name:lower(), { ends = ends, reason = reason, by = gm, t = os.time() })
end

function SpireMod.clearCharBan(name)
	local store = kv.scoped("spirebound-bans")
	local had = SpireMod.charBan(name) ~= nil
	store:set(name:lower(), {})
	return had
end

-- Pure: what the GM log says this name has had so far (warnings, mutes, bans), so a GM can pick the next step
function SpireMod.history(name, log)
	local n = { muted = 0, banned = 0 }
	local key = (name or ""):lower()
	for _, e in ipairs(log or {}) do
		if (e.target or ""):lower() == key and n[e.action] then
			n[e.action] = n[e.action] + 1
		end
	end
	return n
end

-- Pure: parse "!report <name>, <what happened>"
function SpireMod.parseReport(param)
	local name, what = (param or ""):match("^%s*([^,]+),%s*(.+)$")
	if not name or #what < 5 then
		return nil
	end
	return (name:gsub("%s+$", "")):sub(1, 30), what:sub(1, 300)
end
