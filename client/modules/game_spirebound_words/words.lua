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
	-- The engine's combat line has a double space when the hit was a plain attack ("loses 3 hitpoints due to your  attack.",
	-- Canary v3.6.1 Game::combatChangeHealth leaves the spell name empty; first-hour play, 2026-12-23)
	text = text:gsub("due to your  attack", "due to your attack")
	local list = text:match("^You were blessed with (.-)%.?$")
	if not list then
		return text
	end
	-- "A, B, and C" (the engine's form, seen in the client), "A, B and C" or "A and B": count the names
	list = list:gsub(",? and ", ", ")
	local n = 1
	for _ in list:gmatch(",") do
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

-- OTClient's connect() turns g_game.onTextMessage into a list of listeners, and a module that connects after this one
-- would be handed the engine's line as it came (found in the client, FB13). So the whole list is wrapped again each time
-- the game starts, once every module has connected; a rewritten line no longer matches, so wrapping twice is harmless.
local inner, mine

local function wrap()
	local cur = g_game.onTextMessage
	if cur == nil or cur == mine then
		return
	end
	inner = cur
	mine = function(mode, message)
		return signalcall(cur, mode, W.rewrite(message, language()))
	end
	g_game.onTextMessage = mine
end

function init()
	if not g_game then
		return
	end
	wrap()
	connect(g_game, { onGameStart = wrap })
end

function terminate()
	if not g_game then
		return
	end
	disconnect(g_game, { onGameStart = wrap })
	if g_game.onTextMessage == mine and inner then
		g_game.onTextMessage = inner
	end
	inner, mine = nil, nil
end
