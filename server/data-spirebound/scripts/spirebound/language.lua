-- !language en|pt|es: pick the language of Spirebound's server messages and the Journal (roadmap 6.3).
-- The client's language picker tells the server its language (client/modules/client_locales), so a player picks once
-- The language message also carries the commands that are switched off this season (the Fortune Hall, FB7), so the
-- Journal's Commands tab leaves them out even when it is the first tab a player opens (seen in a client 2026-12-23).
local function closed()
	return SpireJournal and SpireJournal.closedCommands and SpireJournal.closedCommands() or nil
end

local fromClient = CreatureEvent("SpireLanguageOpcode")
function fromClient.onExtendedOpcode(player, op, buffer)
	if op ~= SpireClient.OPCODE or not buffer:find('"t"%s*:%s*"lang"') then
		return true
	end
	local lang = buffer:match('"lang"%s*:%s*"(%a+)"')
	local picked = buffer:find('"picked"%s*:%s*1') ~= nil
	local set = SpireI18n.fromClient(player:kv():scoped("spirebound-lang"):get("lang"), lang, picked)
	if set and SpireI18n.setLang(player, set) then
		player:sendTextMessage(MESSAGE_STATUS, "Language set to " .. SpireI18n.LANGS[set] .. ".")
	end
	-- always answered: the client forgets the language when it reloads its modules (a pick of the language the
	-- server already holds changed nothing here, and the Journal and windows stayed English until the next login)
	SpireClient.send(player, { t = "lang", lang = SpireI18n.langOf(player), off = closed() })
	return true
end
fromClient:register()

local login = CreatureEvent("SpireLanguageLogin")
function login.onLogin(player)
	player:registerEvent("SpireLanguageOpcode")
	SpireI18n.load(player)
	SpireClient.send(player, { t = "lang", lang = SpireI18n.langOf(player), off = closed() })
	return true
end
login:register()

local cmd = TalkAction("!language")
function cmd.onSay(player, words, param)
	local pick = param:lower():gsub("%s", "")
	if SpireI18n.LANGS[pick] then
		SpireI18n.setLang(player, pick)
		SpireClient.send(player, { t = "lang", lang = pick, off = closed() })
		player:sendTextMessage(MESSAGE_STATUS, "Language set to " .. SpireI18n.LANGS[pick] .. ".")
	else
		player:sendTextMessage(MESSAGE_STATUS, "Say !language en, !language pt (Português) or !language es (Español).")
	end
	return false
end
cmd:separator(" ")
cmd:groupType("normal")
cmd:register()
