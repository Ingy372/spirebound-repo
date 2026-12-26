-- The Spire Shop window (roadmap SH2; client: client/modules/game_spirebound/shop.lua; rules: lib/spirebound/shop.lua).
-- Client -> server (extended opcode 210, JSON): {t="shopwin", a="open"|"cat"|"tryon"|"buy", cat, id}
-- Server -> client: {t="shopwin", coins, cats=[{id,name,n}], cat, items=[...]}, {t="shopwinclose"}, and after a try-on or
-- a purchase {t="shopwinsaid", text, ok}.
-- While the shop is off (SpireShop.ENABLED, until launch) the window does not open: nothing is sold. Staff (Jay's own
-- character) may look round and try things on while it is off; every buy is refused (Jay, 2026-12-26: "what does the
-- store look like and offer?").
-- Try-on: an outfit or mount (its placeholder picture until its art is made) worn for five minutes in a town, once a day
-- per item per character; it ends at once on leaving town, on logout, or when the five minutes are up. A try-on is a
-- look only: the character's own outfit is never changed or saved, and a tried-on mount gives no speed.
local T = SpireShop.TRYON
local W = SpireShopWindow or {}
SpireShopWindow = W
W.active = W.active or {} -- player id -> { id, at, ev }
W.mountTryOn = W.mountTryOn or {} -- player id -> the mount look being tried on

-- A tried-on mount is a picture only. The riding rules (lib/spirebound/mounts.lua) would refuse it in town, or count it
-- as riding (with the riders' speed); a running try-on's own look is let through as neither: no rider, no speed.
if SpireMounts and SpireMounts.tryMount and not W.wrappedMount then
	W.wrappedMount = true
	local tryMount = SpireMounts.tryMount
	SpireMounts.tryMount = function(player, lookMount, ...)
		if player and W.mountTryOn[player:getId()] == lookMount then
			return nil
		end
		return tryMount(player, lookMount, ...)
	end
end

local function tryStore(player)
	return player:kv():scoped(T.STORE)
end

-- One item as the window shows it
function W.row(player, e, now)
	local pic, placeholder = SpireShop.previewOf(e, player:getSex())
	local acc = player:getAccountId()
	local owned = SpireShop.isLook(e) and SpireShop.owned(player):get(e.id) ~= nil
	local row = { id = e.id, name = e.name, label = SpireShop.label(e), price = e.price or 0, given = e.given == true,
		at = e.at, pic = pic, placeholder = placeholder == true, owned = owned, kind = e.kind }
	if SpireShop.canTryOn(e) then
		local ok, why = SpireShop.tryOnCheck(e, "town", tryStore(player):get(e.id), now)
		row.tryon = ok and "yes" or "used"
		row.tryonWhy = why
	else
		row.tryon = "no"
	end
	if e.given then
		row.buy = false
		row.why = string.format("Given to accounts that have bought %d coins in all: never sold.", e.at or 0)
	else
		local can, why = SpireShop.canBuy(SpireShop.coinsOf(player), e, SpireSeason.current())
		row.buy = can
		row.why = why
	end
	return row
end

-- The window's message for one category (the first one when cat is unknown)
function W.build(player, cat, now)
	now = now or os.time()
	local season = SpireSeason.current()
	local cats, chosen = {}, nil
	for _, c in ipairs(SpireShop.CATEGORIES) do
		local n = 0
		for _, e in ipairs(SpireShop.catalog) do
			if c.kinds[e.kind] and SpireShop.inWindow(e, season) then
				n = n + 1
			end
		end
		if n > 0 then
			table.insert(cats, { id = c.id, name = c.name, n = n })
			if c.id == cat or (not chosen and not cat) then
				chosen = c
			end
		end
	end
	if not chosen then
		for _, c in ipairs(SpireShop.CATEGORIES) do
			if c.id == (cats[1] and cats[1].id) then
				chosen = c
			end
		end
	end
	local items = {}
	for _, e in ipairs(SpireShop.catalog) do
		if chosen and chosen.kinds[e.kind] and SpireShop.inWindow(e, season) then
			table.insert(items, W.row(player, e, now))
		end
	end
	local o = player:getOutfit()
	return { t = "shopwin", coins = SpireShop.coinsOf(player), currency = SpireShop.CURRENCY, cats = cats,
		cat = chosen and chosen.id or "", items = items,
		me = { type = o.lookType, head = o.lookHead, body = o.lookBody, legs = o.lookLegs, feet = o.lookFeet, addons = o.lookAddons },
		note = "Everything here is looks, homes and comforts: nothing gives strength. Coins are bought on the website." }
end

-- Is a try-on running for this player? Returns its record.
function W.tryingOn(player)
	return W.active[player:getId()]
end

function W.endTryOn(player, why)
	local rec = W.active[player:getId()]
	W.active[player:getId()] = nil
	W.mountTryOn[player:getId()] = nil
	if rec and rec.ev then
		stopEvent(rec.ev)
	end
	if player:getCondition(CONDITION_OUTFIT, CONDITIONID_COMBAT, T.SUBID) then
		player:removeCondition(CONDITION_OUTFIT, CONDITIONID_COMBAT, T.SUBID)
	end
	if rec and why then
		logger.info("[Spirebound] shop: {}'s try-on of {} ended ({})", player:getName(), rec.id, why)
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, why == "town" and "You left town: the try-on ends." or "The try-on is over.")
	end
end

-- watch a running try-on once a second: leaving town ends it
local function watch(pid)
	local p = Player(pid)
	local rec = W.active[pid]
	if not p or not rec then
		W.active[pid] = nil
		return
	end
	if SpirePvP.zoneAt(p:getPosition()) ~= "town" then
		W.endTryOn(p, "town")
		return
	end
	if os.time() - rec.at >= T.SECONDS then
		W.endTryOn(p, "time")
		return
	end
	rec.ev = addEvent(watch, 1000, pid)
end

-- Try a look on. Returns ok, why.
function W.tryOn(player, id, now)
	now = now or os.time()
	local e = SpireShop.get(id)
	if not e or not SpireShop.inWindow(e, SpireSeason.current()) then
		return false, "There is no such item."
	end
	local ok, why = SpireShop.tryOnCheck(e, SpirePvP.zoneAt(player:getPosition()), tryStore(player):get(e.id), now)
	if not ok then
		return false, why
	end
	W.endTryOn(player)
	local pic = SpireShop.previewOf(e, player:getSex())
	local o = player:getOutfit()
	if pic.outfit then
		o.lookType, o.lookAddons = pic.outfit, 3
	end
	if pic.mount then
		o.lookMount = pic.mount
		W.mountTryOn[player:getId()] = pic.mount
	end
	local c = Condition(CONDITION_OUTFIT, CONDITIONID_COMBAT)
	c:setParameter(CONDITION_PARAM_SUBID, T.SUBID)
	c:setTicks(T.SECONDS * 1000)
	c:setOutfit(o)
	player:addCondition(c)
	tryStore(player):set(e.id, now)
	W.active[player:getId()] = { id = e.id, at = now }
	W.active[player:getId()].ev = addEvent(watch, 1000, player:getId())
	logger.info("[Spirebound] shop: {} tries on {} (look {}, mount {})", player:getName(), e.id, pic.outfit or 0, pic.mount or 0)
	return true, "You try on " .. e.name .. " for five minutes. It ends when you leave town. (A look only: your own outfit is unchanged.)"
end

local CLOSED_NOTE = "Look only: the shop is shut until launch. You can browse and try things on; nothing can be bought."

-- May this player look round while the shop is shut? Staff only.
function W.lookOnly(player)
	return not SpireShop.ENABLED and player:getGroup():getAccess()
end

function W.handle(player, buffer)
	if not buffer:find('"t"%s*:%s*"shopwin"') then
		return nil
	end
	local lookOnly = W.lookOnly(player)
	if not SpireShop.ENABLED and not lookOnly then
		SpireClient.send(player, { t = "shopwinclose" })
		player:sendTextMessage(MESSAGE_STATUS, "The shop opens when Spirebound launches. It sells cosmetics and house decorations only: never power.")
		return false
	end
	local a = buffer:match('"a"%s*:%s*"(%a+)"')
	local id = buffer:match('"id"%s*:%s*"([%w_]+)"')
	local cat = buffer:match('"cat"%s*:%s*"([%w_]+)"')
	local said, ok
	logger.info("[Spirebound] shop window: {} pressed {} {}", player:getName(), a or "?", id or cat or "")
	if a == "tryon" then
		ok, said = W.tryOn(player, id)
		cat = cat or (SpireShop.get(id) and SpireShop.categoryOf(SpireShop.get(id)).id)
	elseif a == "buy" and lookOnly then
		ok, said = false, CLOSED_NOTE
	elseif a == "buy" then
		local e = SpireShop.get(id)
		if e and SpireShop.inWindow(e, SpireSeason.current()) then
			ok, said = SpireShop.buy(player, e)
			said = ok and ("You bought " .. e.name .. ".") or said
		else
			ok, said = false, "There is no such item."
		end
	end
	local msg = W.build(player, cat)
	if lookOnly then
		msg.note = CLOSED_NOTE
		for _, row in ipairs(msg.items) do
			row.buy = false
		end
	end
	SpireClient.send(player, msg)
	if said then
		SpireClient.send(player, { t = "shopwinsaid", text = said, ok = ok == true })
		if not ok then
			player:sendCancelMessage(said)
		end
	end
	return ok ~= false
end

local opcode = CreatureEvent("SpireShopWindowOpcode")
function opcode.onExtendedOpcode(player, op, buffer)
	if op == SpireClient.OPCODE then
		W.handle(player, buffer)
	end
	return true
end
opcode:register()

local login = CreatureEvent("SpireShopWindowLogin")
function login.onLogin(player)
	player:registerEvent("SpireShopWindowOpcode")
	-- a try-on never outlives the session it was started in
	if player:getCondition(CONDITION_OUTFIT, CONDITIONID_COMBAT, T.SUBID) then
		player:removeCondition(CONDITION_OUTFIT, CONDITIONID_COMBAT, T.SUBID)
	end
	return true
end
login:register()

local logout = CreatureEvent("SpireShopWindowLogout")
function logout.onLogout(player)
	W.endTryOn(player)
	return true
end
logout:register()
