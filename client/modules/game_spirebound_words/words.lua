-- FB13: the engine's own death line names Tibia's blessings ("You were blessed with Twist Of Fate, ... The Embrace Of
-- Tibia"), and no server script sees it before it is sent (Canary v3.6.1, Player::death). Every text message reaches the
-- client through one Lua function, g_game.onTextMessage (modules/gamelib/textmessages.lua), which hands it to the console,
-- the centre text and every other module. This module wraps that function once and rewrites the line into our own words
-- before any of them sees it, so no window ever shows a Tibia name. Only players on our client are covered (the server
-- line itself is unchanged; the engine-patch route is written down in ROADMAP_DONE.md FB13).
-- tools/check_client_words.py runs SpireWords.rewrite from this file with the cases a death can send.

SpireWords = SpireWords or {}
local W = SpireWords

W.TEXT = {
	en = { one = "You were protected by 1 blessing.", many = "You were protected by %d blessings." },
	pt = { one = "Você estava protegido por 1 bênção.", many = "Você estava protegido por %d bênçãos." },
	es = { one = "Estabas protegido por 1 bendición.", many = "Estabas protegido por %d bendiciones." },
}

-- Pure: the line a player sees in place of `text` (unchanged when it is not the blessing line)
function W.rewrite(text, lang)
	if type(text) ~= "string" then
		return text
	end
	local list = text:match("^You were blessed with (.-)%.?$")
	if not list then
		return text
	end
	local n = 1
	for _ in list:gmatch(",") do
		n = n + 1
	end
	if list:find(" and ", 1, true) then
		n = n + 1
	end
	local t = W.TEXT[lang or "en"] or W.TEXT.en
	return n == 1 and t.one or string.format(t.many, n)
end

local function language()
	local m = modules and modules.game_spirebound
	local ui = m and m.SpireJournalUi
	return ui and ui.lang or "en"
end

local original

function init()
	if original or not g_game or not g_game.onTextMessage then
		return
	end
	original = g_game.onTextMessage
	g_game.onTextMessage = function(mode, message)
		return original(mode, W.rewrite(message, language()))
	end
end

function terminate()
	if original then
		g_game.onTextMessage = original
		original = nil
	end
end
