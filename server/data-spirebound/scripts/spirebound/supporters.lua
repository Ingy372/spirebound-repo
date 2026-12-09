-- Spire Shop memorials, guild banners and supporter rewards (roadmap SH6, server half; rules in
-- lib/spirebound/services.lua: SpireMemorials, SpireBanners, SpireSupport).
--   !gravestone                         what your account can put on a Memorial place, and how this one looks
--   !gravestone stone <granite|marble|gilt> [for <Character>]
--   !gravestone epitaph <your words> [for <Character>]
--   !gravestone candles [for <Character>]      a ring of candles that burns this season
--   !gravestone statue [for <Character>]       a small statue in the character's last outfit
--     "for <Character>": a character on your own account (a fallen Death Game character, say); without it, yourself.
--   !guildbanner                        your guild's banner
--   !guildbanner <field> <border> <emblem>     set it (any member, once the guild owns a banner)
-- Supporter rewards are given by SpireShop.creditPurchase, which the payment system (roadmap 7.3) calls for every coin
-- pack bought; test coins (/shopgrant) never count.
local M, B, Sup = SpireMemorials, SpireBanners, SpireSupport

function M.style(name)
	return kv.scoped(M.STORE):get(name) or {}
end

-- the character this is for: a name on the speaker's own account, or the speaker
local function target(player, param)
	local rest, name = param:match("^(.-)%s+for%s+(%u.-)%s*$")
	if name then
		local q = db.storeQuery("SELECT `account_id`, `name`, `looktype`, `lookhead`, `lookbody`, `looklegs`, `lookfeet`, `lookaddons` FROM `players` WHERE `name` = "
			.. db.escapeString(name))
		if q then
			local acc, exact = Result.getNumber(q, "account_id"), Result.getString(q, "name")
			local look = { lookType = Result.getNumber(q, "looktype"), lookHead = Result.getNumber(q, "lookhead"),
				lookBody = Result.getNumber(q, "lookbody"), lookLegs = Result.getNumber(q, "looklegs"),
				lookFeet = Result.getNumber(q, "lookfeet"), lookAddons = Result.getNumber(q, "lookaddons") }
			Result.free(q)
			if acc == player:getAccountId() then
				return exact, rest, look
			end
		end
	end
	local o = player:getOutfit()
	return player:getName(), param, { lookType = o.lookType, lookHead = o.lookHead, lookBody = o.lookBody,
		lookLegs = o.lookLegs, lookFeet = o.lookFeet, lookAddons = o.lookAddons }
end

function M.dress(player, param)
	local name, rest, look = target(player, param or "")
	local verb, arg = rest:match("^%s*(%a+)%s*(.-)%s*$")
	verb = verb and verb:lower()
	local acc = player:getAccountId()
	local style = M.style(name)
	local credit, said
	if verb == "stone" then
		local s = M.STONES[(arg or ""):lower()]
		if not s then
			return false, "Say !gravestone stone granite, marble or gilt."
		end
		credit, style.stone, said = s.credit, (arg or ""):lower(), s.label .. " stone"
	elseif verb == "epitaph" then
		local ok, text = M.checkEpitaph(arg)
		if not ok then
			return false, text
		end
		credit, style.epitaph, said = M.EPITAPH, text, 'the epitaph "' .. text .. '"'
	elseif verb == "candles" then
		credit, style.candles, said = M.CANDLES, SpireSeason.current(), "a ring of candles for this season"
	elseif verb == "statue" then
		credit, style.statue, said = M.STATUE, look, "a small statue in " .. name .. "'s last outfit"
	else
		return false, "Say !gravestone stone <granite|marble|gilt>, epitaph <words>, candles or statue (add: for <Character>)."
	end
	if not SpireShop.useCredit(acc, credit) then
		return false, "Your account has none of that. It is in the Spire Shop: !shop buy " .. credit .. "."
	end
	kv.scoped(M.STORE):set(name, style)
	SpireSave.now("memorial dressed")
	logger.info("[Spirebound] memorial: {} gave {}'s place {}", player:getName(), name, verb)
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, name .. "'s place on the Memorial now has " .. said .. ".")
	return true
end

local grave = TalkAction("!gravestone")
function grave.onSay(player, words, param)
	if param:match("^%s*$") then
		local acc, c = player:getAccountId(), SpireShop.credits(player:getAccountId())
		local lines = { "Your Memorial place: " .. (M.suffix(M.style(player:getName()), SpireSeason.current()):gsub("^ %- ", "") ~= ""
			and M.suffix(M.style(player:getName()), SpireSeason.current()):gsub("^ %- ", "") or "plain"), "", "Your account can still put on:" }
		for _, e in ipairs(SpireShop.catalog) do
			if e.kind == "memorial" then
				table.insert(lines, string.format("  %s: %d", e.name, c[e.id] or 0))
			end
		end
		table.insert(lines, "")
		table.insert(lines, "!gravestone stone <granite|marble|gilt> | epitaph <words> | candles | statue   (add: for <Character>)")
		player:showTextDialog(2821, table.concat(lines, "\n"))
		return false
	end
	local ok, why = M.dress(player, param)
	if not ok then
		player:sendCancelMessage(why)
	end
	return false
end
grave:separator(" ")
grave:groupType("normal")
grave:register()

-- ---------------------------------------------------------------- guild banners
function B.store(guildId)
	return kv.scoped("spirebound-guild-shop"):scoped(tostring(guildId))
end

-- A banner emblem pack bought by a member opens the guild's next pack (SpireShop.buy calls this)
function B.openPack(guildId)
	local s = B.store(guildId)
	local n = math.min((tonumber(s:get("packs")) or 0) + 1, #B.PACKS)
	s:set("packs", n)
	return n
end

local banner = TalkAction("!guildbanner")
function banner.onSay(player, words, param)
	local g = player:getGuild()
	if not g then
		player:sendCancelMessage("You are not in a guild.")
		return false
	end
	local s = B.store(g:getId())
	local field, border, emblem = param:lower():match("^%s*(%a+)%s+(%a+)%s+(%a+)%s*$")
	if not field then
		local b = s:get("banner")
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, b and string.format("Your guild's banner: a %s field, a %s border, a %s.", b.field, b.border, b.emblem)
			or "Your guild has no banner yet. A member can buy one in the Spire Shop (guild_banner), then say !guildbanner <field> <border> <emblem>.")
		return false
	end
	if (tonumber(s:get("guild_banner")) or 0) < 1 then
		player:sendCancelMessage("Your guild has no banner yet: a member can buy one in the Spire Shop (guild_banner).")
		return false
	end
	local ok, why = B.check(field, border, emblem, tonumber(s:get("packs")) or 0)
	if not ok then
		player:sendCancelMessage(why)
		return false
	end
	s:set("banner", { field = field, border = border, emblem = emblem, by = player:getName(), at = os.time() })
	logger.info("[Spirebound] guild banner: {} set {} {} {} for guild {}", player:getName(), field, border, emblem, g:getId())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Your guild now flies a %s banner with a %s border and a %s.", field, border, emblem))
	return false
end
banner:separator(" ")
banner:groupType("normal")
banner:register()

-- ---------------------------------------------------------------- supporter rewards
-- Count a coin purchase on the account: lifetime coins, the month, and every reward and title it has now earned.
-- The payment system (roadmap 7.3) calls this; test coins never do. Returns the rewards newly given.
function SpireShop.creditPurchase(accountId, coins, now)
	now = now or os.time()
	local s = SpireShop.accountScope(accountId)
	local before = tonumber(s:get(Sup.STORE_LIFETIME)) or 0
	local after = before + math.max(0, math.floor(coins or 0))
	s:set(Sup.STORE_LIFETIME, after)
	local months = s:get(Sup.STORE_MONTHS) or {}
	months[os.date("!%Y-%m", now)] = true
	s:set(Sup.STORE_MONTHS, months)
	local count = 0
	for _ in pairs(months) do
		count = count + 1
	end
	local legacy = SpireSeason.accountKv(accountId)
	local titles = legacy:get("titles") or {}
	local loyal = Sup.loyaltyTitle(count)
	if loyal then
		titles[loyal] = 1
	end
	local given = Sup.newRewards(before, after)
	for _, e in ipairs(given) do
		if Sup.TITLE[e.id] then
			titles[Sup.TITLE[e.id]] = 1
		end
		if Sup.EMBLEM[e.id] then
			SpireShop.accountScope(accountId):scoped("owned"):set("emblem_" .. Sup.EMBLEM[e.id], now)
		end
		if e.id == "supporter_mantle" or e.id == "supporter_courser" then
			SpireShop.accountScope(accountId):scoped("owned"):set(e.id, now) -- a look on the account, like an opened token
		end
		if e.id == "supporter_plinth" then
			kv.scoped("spirebound-plinths"):set(tostring(accountId), { season = SpireSeason.current(), at = now })
		end
		logger.info("[Spirebound] supporter: account {} earned {} ({} coins bought in all)", accountId, e.id, after)
	end
	legacy:set("titles", titles)
	-- characters online now get the titles at once (the others at their next login, SpireSeason.applyLegacy)
	for _, p in ipairs(Game.getPlayers()) do
		if p:getAccountId() == accountId then
			SpireSeason.applyLegacy(p)
			for _, e in ipairs(given) do
				p:sendTextMessage(MESSAGE_EVENT_ADVANCE, "Thank you for supporting Spirebound: " .. e.name .. " is yours.")
			end
		end
	end
	return given, after, loyal
end
