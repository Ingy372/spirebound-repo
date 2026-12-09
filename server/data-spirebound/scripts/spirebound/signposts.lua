-- Signposts, the game side (lib/spirebound/signposts.lua): a light pass over online players every few seconds says
-- each pointer once, when its moment comes; the first cooked dish is caught where it happens.
local P = SpireSignposts

local pass = GlobalEvent("SpireSignposts")
function pass.onThink(interval)
	for _, player in ipairs(Game.getPlayers()) do
		if not player:getGroup():getAccess() then
			P.check(player)
		end
	end
	return true
end
pass:interval(5000)
pass:register()

-- The first dish: SpireCooking.learn runs when a cook finds a recipe, which is the first meal they make
local wrap = GlobalEvent("SpireSignpostsWrap")
function wrap.onStartup()
	local learn = SpireCooking and SpireCooking.learn
	if type(learn) == "function" and not P.wrappedLearn then
		P.wrappedLearn = true
		SpireCooking.learn = function(player, d, ...)
			local r = { learn(player, d, ...) }
			if type(player) == "userdata" then
				P.once(player, "cooked")
			end
			return (table.unpack or unpack)(r) -- the engine runs LuaJIT, which has only unpack
		end
	end
	return true
end
wrap:register()
