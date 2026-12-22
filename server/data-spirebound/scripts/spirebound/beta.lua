-- The beta welcome line (roadmap BT3; the switch and the text: lib/spirebound/beta.lua). Every login while the beta is
-- on, a few seconds in, so it comes after the login messages and is not lost among them.
SpireBeta.DELAY = 4000

local login = CreatureEvent("SpireBetaWelcome")
function login.onLogin(player)
	if not SpireBeta.on() then
		return true
	end
	local pid = player:getId()
	addEvent(function()
		local p = Player(pid)
		if p then
			p:sendTextMessage(MESSAGE_EVENT_ADVANCE, SpireBeta.welcome(SpireBeta.WIPE_DATE))
			SpireBeta.sent = (SpireBeta.sent or 0) + 1
		end
	end, SpireBeta.DELAY)
	return true
end
login:register()
