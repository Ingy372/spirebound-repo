-- Languages (roadmap 6.3). English is the source text. Players pick a language with !language en|pt|es.
-- Every text sent with player:sendTextMessage is looked up in the player's language table
-- (lib/spirebound/i18n_pt.lua, i18n_es.lua): exact sentences first, then patterns with captures.
-- Anything with no translation is sent in English, so a missing line never breaks the game.
SpireI18n = {
	LANGS = { en = "English", pt = "Português (Brasil)", es = "Español" },
	dict = {}, -- lang -> { exact = {...}, rules = { {pattern, replacement}, ... }, items = { exact = {...}, rules = {...} } }
	cache = {}, -- guid -> lang (only non-English entries are stored)
}

-- items: the parts of a list said inside a line ("600 gold, 4,950 experience, the keepsake ..."), used only for a
-- capture that a rule marks as translated, so "<n> gold" can never touch a whole line.
function SpireI18n.register(lang, exact, rules, items)
	items = items or {}
	SpireI18n.dict[lang] = { exact = exact or {}, rules = rules or {}, items = { exact = items.exact or {}, rules = items.rules or {} } }
end

-- One text against one language's table: the exact sentence, else the first pattern that matches.
-- A rule's third field lists captures that are themselves translated (a quest step inside "Not done yet: ...").
-- Returns nil when nothing matches.
local function lookup(lang, d, text, depth)
	local hit = d.exact[text]
	if hit then
		return hit
	end
	for _, rule in ipairs(d.rules) do
		local out, n
		if rule[3] and depth < 3 then
			local inner = {}
			for _, i in ipairs(rule[3]) do
				inner[i] = true
			end
			local unknown = false
			out, n = text:gsub(rule[1], function(...)
				local caps = { ... }
				return (rule[2]:gsub("%%(.)", function(ch)
					local i = tonumber(ch)
					if not i then
						return ch -- "%%" is a plain percent sign
					end
					local c = caps[i] or ""
					if not inner[i] then
						return c
					end
					local t = SpireI18n.translate(lang, c, depth + 1)
					if t == c and c:find("%a") then
						unknown = true -- a part we cannot translate: the whole line stays English
					end
					return t
				end))
			end)
			if unknown then
				n = 0
			end
		else
			out, n = text:gsub(rule[1], rule[2])
		end
		if n > 0 then
			return out
		end
	end
	return nil
end

-- Sentences of a text ("A. B! C?" -> "A.", "B!", "C?"); quest offers are said with their reward and
-- "Say {yes} or {no}." joined on, so a line can be built from parts the table knows one by one.
local function sentences(text)
	local out, start = {}, 1
	for stop in text:gmatch("[%.!%?]() ") do
		table.insert(out, text:sub(start, stop - 1))
		start = stop + 1
	end
	table.insert(out, text:sub(start))
	return out
end
SpireI18n.sentences = sentences

-- Pure: translate one text for a language. Returns the text unchanged if nothing matches.
-- When the whole text is unknown, it is tried as a run of known parts (each part one or more whole
-- sentences); only a text whose every part is known is translated, so a line is never half English.
-- Pure: numbers the English way (4,950 and 1,234,567) written the way Portuguese and Spanish write them (4.950,
-- 1.234.567). Only digits already grouped with commas change: a list ("1, 2") or a plain number (a year, an id) never
-- does. Every translated line passes through it (SpireI18n.translate), so no reply needs its own formatter.
SpireI18n.POINT_THOUSANDS = { pt = true, es = true }
function SpireI18n.numbers(lang, text)
	if not SpireI18n.POINT_THOUSANDS[lang] or type(text) ~= "string" or not text:find("%d,%d%d%d") then
		return text
	end
	local out, n = text, 1
	while n > 0 do -- 1,234,567 takes two passes: 1.234,567, then 1.234.567
		out, n = out:gsub("(%d),(%d%d%d)%f[%D]", "%1.%2")
	end
	return out
end

function SpireI18n.translate(lang, text, depth)
	local out = SpireI18n.translateParts(lang, text, depth)
	if (depth or 0) == 0 and out ~= text then
		out = SpireI18n.numbers(lang, out)
	end
	return out
end

function SpireI18n.translateParts(lang, text, depth)
	local d = SpireI18n.dict[lang]
	if not d or type(text) ~= "string" then
		return text
	end
	depth = depth or 0
	local hit = lookup(lang, d, text, depth)
	if hit then
		return hit
	end
	local parts = sentences(text)
	if depth > 0 and #parts == 1 then
		-- a capture inside a line: a known part as it stands (it may hold commas: a herd and its meadow), else a list
		-- of known items, every item or none
		local whole = lookup(lang, d.items, text, depth)
		if whole then
			return whole
		end
		local out = {}
		for item in (text .. ", "):gmatch("(.-), ") do
			local t = lookup(lang, d.items, item, depth)
			if not t then
				return text
			end
			table.insert(out, t)
		end
		return table.concat(out, ", ")
	end
	if #parts < 2 or #parts > 16 then
		return text
	end
	local best = { [0] = "" } -- best[i]: the first i sentences, translated
	for i = 1, #parts do
		for j = i - 1, 0, -1 do
			if best[j] then
				local t = lookup(lang, d, table.concat(parts, " ", j + 1, i), depth)
				if t then
					best[i] = j == 0 and t or (best[j] .. " " .. t)
					break
				end
			end
		end
	end
	return best[#parts] or text
end

function SpireI18n.langOf(player)
	return SpireI18n.cache[player:getGuid()] or "en"
end

function SpireI18n.setLang(player, lang)
	if not SpireI18n.LANGS[lang] then
		return false
	end
	player:kv():scoped("spirebound-lang"):set("lang", lang)
	SpireI18n.cache[player:getGuid()] = lang ~= "en" and lang or nil
	return true
end

-- Pure: the language to store when the client says which language it runs in, or nil for no change. stored: what the
-- character has chosen before (nil = never). picked: the player has just chosen it in the client's language picker;
-- otherwise the client's language only fills in for a character that has never chosen (so "!language es" is kept).
function SpireI18n.fromClient(stored, lang, picked)
	if type(lang) ~= "string" or not SpireI18n.LANGS[lang] then
		return nil
	end
	if lang == stored or (stored ~= nil and not picked) then
		return nil
	end
	return lang
end

function SpireI18n.load(player)
	local lang = player:kv():scoped("spirebound-lang"):get("lang")
	SpireI18n.cache[player:getGuid()] = (lang and lang ~= "en" and SpireI18n.LANGS[lang]) and lang or nil
	SpireI18n.hookNpc()
end

-- NPC dialogue goes through NpcHandler:say; translate it the same way (roadmap 6.3b).
-- Hooked on first login because the NPC library loads after this file. A missing translation or
-- an error sends the English line, so dialogue can never break.
function SpireI18n.hookNpc()
	if SpireI18n.npcHooked or not NpcHandler or not NpcHandler.say then
		return
	end
	SpireI18n.npcHooked = true
	local origSay = NpcHandler.say
	function NpcHandler:say(message, npc, player, ...)
		if type(message) == "string" and player then
			local ok, out = pcall(SpireI18n.t, player, message)
			if ok and out ~= message then
				message = SpireI18n.toLatin1(out)
			end
		end
		return origSay(self, message, npc, player, ...)
	end
end

-- Translate a text for a player
function SpireI18n.t(player, text)
	local lang = SpireI18n.langOf(player)
	if lang == "en" then
		return text
	end
	return SpireI18n.translate(lang, text)
end

-- One line of a page (the Journal): as it stands, else without its indent and its "[x] " or "[ ] ", which are put back
-- (the Journal colours a line by them).
function SpireI18n.translateLine(lang, line)
	local out = SpireI18n.translate(lang, line)
	if out ~= line or type(line) ~= "string" then
		return out
	end
	local mark, rest = line:match("^(  )(.+)$") -- one step of indent at a time: some lines are known with theirs
	if not mark then
		mark, rest = line:match("^(%s+)(.+)$")
	end
	if not mark then
		mark, rest = line:match("^(%[[x ]%] )(.+)$")
	end
	return mark and mark .. SpireI18n.translateLine(lang, rest) or line
end

-- A text of one or more lines (a pop-up window's title, words, buttons and choices): as a whole, else line by line.
function SpireI18n.translateText(lang, text)
	if type(text) ~= "string" then
		return text
	end
	local whole = SpireI18n.translate(lang, text)
	if whole ~= text or not text:find("\n", 1, true) then
		return whole
	end
	local lines = {}
	for line in (text .. "\n"):gmatch("(.-)\n") do
		table.insert(lines, SpireI18n.translateLine(lang, line))
	end
	return table.concat(lines, "\n")
end

-- A page's title and lines for a player, changed in place; returns the title
function SpireI18n.page(player, title, lines)
	local lang = SpireI18n.langOf(player)
	if lang == "en" then
		return title
	end
	for i, l in ipairs(lines) do
		lines[i] = SpireI18n.translateLine(lang, l)
	end
	return SpireI18n.translate(lang, title)
end

-- The game protocol carries Latin-1 text (the client turns it into UTF-8 for display), but our translation
-- files are UTF-8. Convert accented letters (U+0080..U+00FF) to single Latin-1 bytes before sending.
function SpireI18n.toLatin1(text)
	if type(text) ~= "string" then
		return text
	end
	return (text:gsub("([\194\195])([\128-\191])", function(a, b)
		return string.char((a:byte() - 194) * 64 + 128 + (b:byte() - 128))
	end))
end

-- Wrap the message senders once. If translation ever throws, the English text goes out instead.
if not SpireI18n.hooked then
	SpireI18n.hooked = true
	local origSend = Player.sendTextMessage
	function Player:sendTextMessage(messageType, text, ...)
		local ok, out = pcall(SpireI18n.t, self, text)
		if ok and out ~= text then
			out = SpireI18n.toLatin1(out)
		end
		return origSend(self, messageType, ok and out or text, ...)
	end
	local origDialog = Player.showTextDialog
	function Player:showTextDialog(itemId, text, ...)
		-- dialogs are many lines: translate line by line
		local ok, out = pcall(function()
			if SpireI18n.langOf(self) == "en" or type(text) ~= "string" then
				return text
			end
			local lines = {}
			for line in (text .. "\n"):gmatch("(.-)\n") do
				table.insert(lines, SpireI18n.t(self, line))
			end
			return table.concat(lines, "\n")
		end)
		return origDialog(self, itemId, ok and out or text, ...)
	end
end

-- Beta job 7 (2026-12-22): the other ways text reaches a player. Cancel lines (the white line at the bottom: a
-- refusal, "You learn ... at level 17."), the text of a window (the Company Board's hire window), and what the
-- client's own windows are told to show (the spell list's rank and "how it is earned" lines, the shop window's reply).
-- Each falls back to the English if anything goes wrong.
if not SpireI18n.hookedMore then
	SpireI18n.hookedMore = true
	local origCancel = Player.sendCancelMessage
	if origCancel then
		function Player:sendCancelMessage(message, ...)
			if type(message) ~= "string" then
				return origCancel(self, message, ...) -- (a numbered engine refusal: the client words it)
			end
			local ok, out = pcall(SpireI18n.t, self, message)
			if ok and out ~= message then
				out = SpireI18n.toLatin1(out)
			end
			return origCancel(self, ok and out or message, ...)
		end
	end
	-- Pop-up windows: title, words, buttons and choices, for the player the window goes to. The engine's window has no
	-- way to change a button or choice once it is added, so each is kept back (its id and its English) and added when the
	-- window is sent, in the same order: the ids, and so the answer that comes back, stay the same in every language.
	if ModalWindow and ModalWindow.sendToPlayer and ModalWindow.getId then
		local origModal, origButton, origChoice = ModalWindow.sendToPlayer, ModalWindow.addButton, ModalWindow.addChoice
		SpireI18n.modalParts = setmetatable({}, { __mode = "k" }) -- window -> { { add, id, text }, ... }
		local function keep(add)
			return function(self, id, text, ...)
				if type(id) ~= "number" or type(text) ~= "string" then
					return add(self, id, text, ...)
				end
				local parts = SpireI18n.modalParts[self]
				if not parts then
					parts = {}
					SpireI18n.modalParts[self] = parts
				end
				table.insert(parts, { add, id, text })
				return true
			end
		end
		if origButton and origChoice then
			ModalWindow.addButton, ModalWindow.addChoice = keep(origButton), keep(origChoice)
		end
		local function say(lang, text)
			local ok, out = pcall(SpireI18n.translateText, lang, text)
			return ok and type(out) == "string" and out ~= text and SpireI18n.toLatin1(out) or text
		end
		function ModalWindow:sendToPlayer(player, ...)
			local okLang, lang = pcall(SpireI18n.langOf, player)
			lang = okLang and lang or "en"
			if lang ~= "en" and self.getTitle and self.getMessage and self.setTitle and self.setMessage then
				pcall(function()
					local title, text = self:getTitle(), self:getMessage()
					self:setTitle(say(lang, title))
					self:setMessage(say(lang, text))
				end)
			end
			local parts = SpireI18n.modalParts[self]
			SpireI18n.modalParts[self] = nil -- (sent twice: they are in the window already)
			for _, p in ipairs(parts or {}) do
				p[1](self, p[2], lang ~= "en" and say(lang, p[3]) or p[3])
			end
			return origModal(self, player, ...)
		end
	end
	if SpireClient and SpireClient.send then
		local origClient = SpireClient.send
		-- the client module shows these as they come: translated here, in UTF-8 (the client's own windows read UTF-8)
		function SpireClient.send(player, msg)
			pcall(function()
				if type(msg) ~= "table" or SpireI18n.langOf(player) == "en" then
					return
				end
				if msg.t == "spellranks" then
					for _, row in ipairs(msg.list or {}) do
						row.line = SpireI18n.t(player, row.line)
					end
					for _, h in pairs(msg.held or {}) do
						h.kind, h.why = SpireI18n.t(player, h.kind), SpireI18n.t(player, h.why)
					end
				elseif msg.t == "shopwin" then -- the Spire Shop window: its note, category names and each row's reasons (names stay)
					msg.note = SpireI18n.t(player, msg.note)
					for _, c in ipairs(msg.cats or {}) do
						c.name = SpireI18n.t(player, c.name)
					end
					for _, row in ipairs(msg.items or {}) do
						row.label, row.why, row.tryonWhy = SpireI18n.t(player, row.label), SpireI18n.t(player, row.why), SpireI18n.t(player, row.tryonWhy)
					end
				elseif msg.t == "shopwinsaid" and type(msg.text) == "string" then
					msg.text = SpireI18n.t(player, msg.text)
				end
			end)
			return origClient(player, msg)
		end
	end
end

dofile(DATA_DIRECTORY .. "/lib/spirebound/i18n_pt.lua")
dofile(DATA_DIRECTORY .. "/lib/spirebound/i18n_es.lua")
