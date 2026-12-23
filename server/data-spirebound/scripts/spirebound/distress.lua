-- The distress flag (roadmap AI8): words of self-harm, or of harming someone, said where a player's words arrive
-- (!petition, !report, Vesper). They never go to an AI model and are never sorted with tricks: the player gets one kind,
-- fixed line, the flag goes into `spirebound_distress` (the day's report puts it at the top, for Jay), and gamemasters
-- online hear of it at once. The word lists are tools/distress.py's, generated into distress_data.lua (loaded next).

SpireDistress = SpireDistress or {}
local D = SpireDistress

function D.norm(text)
	local t = text or ""
	for k, v in pairs(SpireDistressData.fold) do
		t = t:gsub(k, v)
	end
	t = t:lower():gsub("[^a-z0-9]+", " ")
	t = t:gsub("^%s+", ""):gsub("%s+$", "")
	return " " .. t .. " "
end

-- The language of the first trigger found ("en", "pt", "es"), or nil.
function D.check(text)
	local t = D.norm(text)
	for _, p in ipairs(SpireDistressData.notThis) do
		local s, e = t:find(p, 1, true)
		while s do
			t = t:sub(1, s - 1) .. " | " .. t:sub(e + 1)
			s, e = t:find(p, 1, true)
		end
	end
	for _, tr in ipairs(SpireDistressData.triggers) do
		if t:find(tr[1], 1, true) then
			return tr[2]
		end
	end
	return nil
end

function D.line(lang)
	return SpireDistressData.lines[lang or "en"] or SpireDistressData.lines.en
end

local made = false
local function table_()
	if made then
		return
	end
	db.query([[CREATE TABLE IF NOT EXISTS `spirebound_distress` (`id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY, `at` INT NOT NULL,
		`place` VARCHAR(16) NOT NULL, `guid` INT NOT NULL, `name` VARCHAR(64) NOT NULL, `lang` VARCHAR(4) NOT NULL,
		`text` VARCHAR(200) NOT NULL, KEY `at` (`at`)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4]])
	made = true
end

-- If `text` trips the flag: record it for Jay, tell any gamemaster online, and return the line to give the player
-- (in the language of the words). Otherwise nil, and nothing happens.
function D.flag(player, place, text)
	local found = D.check(text)
	if not found then
		return nil
	end
	local lang = found -- the language the words were written in (a player's setting may still be the default)
	table_()
	db.query(string.format("INSERT INTO `spirebound_distress` (`at`, `place`, `guid`, `name`, `lang`, `text`) VALUES (%d, %s, %d, %s, %s, %s)",
		os.time(), db.escapeString(place), player:getGuid(), db.escapeString(player:getName()), db.escapeString(lang),
		db.escapeString((text or ""):sub(1, 200))))
	for _, p in ipairs(Game.getPlayers()) do
		if p:getGroup():getAccess() then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("A player may need help: %s, through %s. See the top of the day's report.", player:getName(), place))
		end
	end
	logger.warn("[Spirebound] distress flag through {} (the day's report has it)", place)
	return D.line(lang)
end
