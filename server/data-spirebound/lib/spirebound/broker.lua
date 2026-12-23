-- The AI info broker (roadmap AI3; design docs/superpowers/specs/2026-12-21-ai-info-broker-design.md; Jay's answers
-- Q161 and Q162, 2026-12-22: "i will take your recommendations on all of them").
--
-- Vesper sells riddles: only the riddle a secret already has (the same text a message bottle gives), for a secret on
-- the buyer's floor that the buyer has not found, does not hold, and nobody has sold; at half what selling it pays; one
-- a day per character. Never a place, a direction, a plainer hint or what a secret pays. Buying records nothing and
-- makes nothing public: the secret is still found only by touching it, and whoever finds it first may sell it to her.
--
-- She also talks: anything that is not one of her keywords goes, through the database, to tools/broker_talk.py (run
-- by tools/login_server.py), which asks the same small model as "Ask the Arbiter" inside the same key and spending
-- cap. The model only talks; this file decides every sale. With no AI, she answers with her fixed lines below.
SpireBroker = {
	DAILY = 1, -- riddles one character may buy per day (Q161)
	SHARE = 0.5, -- the price: half of what selling the secret pays (Q161)
	OFFER_SECONDS = 600, -- after {riddles}, how long the offer is "on the table" (what her talk may know of it)
	WAIT_SECONDS = 10, -- how long she waits for the AI before giving a fixed line
	ALIVE_SECONDS = 30, -- the bridge counts as running if it wrote its heartbeat this recently
	MAX_QUESTION = 300, -- letters of one line sent to the AI (Ask the Arbiter's limit)
	MAX_BOARD = 20, -- sold secrets her talk may know of (the newest)
	offeredAt = {}, -- guid -> os.time() of the last {riddles}
	pending = {}, -- guid -> the row id waiting for an answer
}

-- Her fixed lines (her voice: sly, unhurried, a trader in whispers). Used with no AI, over a cap, when it is slow, and
-- in place of any answer the checks refuse. Translated in tools/i18n_npc_floor1.py.
SpireBroker.IDLE = {
	"Words are cheap, and I sell nothing cheap. Say {riddles} if you want something worth paying for.",
	"I hear a great deal and repeat very little. Say {riddles}, {secrets}, {sell} or {list}.",
	"Everything has a price. Especially what nobody else knows. Ask me for {riddles}.",
}
SpireBroker.BUSY = "Patience. I am still weighing your last question."

function SpireBroker.idleLine(roll)
	local n = #SpireBroker.IDLE
	return SpireBroker.IDLE[math.min(n, math.floor((roll or math.random()) * n) + 1)]
end

-- ---------------------------------------------------------------- pure rules
function SpireBroker.price(secret)
	return math.floor(SpireSecrets.payout(secret) * SpireBroker.SHARE + 0.5)
end

-- Pure: the secrets she may offer this character. found(id), held(id), publicBy(id) are the character's and the
-- world's records; floor is the floor the buyer stands on.
function SpireBroker.offers(list, floor, found, held, publicBy)
	local out = {}
	for _, s in ipairs(list) do
		if s.floor == floor and type(s.hint) == "string" and s.hint ~= "" and not found(s.id) and not held(s.id) and not publicBy(s.id) then
			table.insert(out, s)
		end
	end
	return out
end

-- Pure: the secret a player means by `name` ("empty camp", "the empty camp"), among `list`; nil if none
function SpireBroker.byName(list, name)
	local want = (name or ""):lower():gsub("^%s+", ""):gsub("%s+$", ""):gsub("%s+", " ")
	for _, s in ipairs(list) do
		local n = s.name:lower()
		if n == want or ("the " .. n) == want or n == ("the " .. want) then
			return s
		end
	end
	return nil
end

-- Pure: may this character buy `secret` now? Returns ok, the line to say, and the price.
-- r = { secret, floor, found, held, publicBy (seller name or nil), bank, boughtToday }
-- A secret that does not exist, lies on another floor or has no riddle gets the same answer as a name she has never
-- heard: her answers never tell a player that something exists.
function SpireBroker.check(r)
	local s = r.secret
	if not s or s.floor ~= r.floor or type(s.hint) ~= "string" or s.hint == "" then
		return false, "I sell no riddle by that name. Say {riddles} to hear what I have."
	end
	if r.found then
		return false, "You found that one yourself. Sell it to me instead: say {sell} and its name."
	end
	if r.held then
		return false, "You hold that riddle already. Your Journal keeps it."
	end
	if r.publicBy then
		return false, "Everyone knows that one already. Read my {list}."
	end
	local price = SpireBroker.price(s)
	if (r.boughtToday or 0) >= SpireBroker.DAILY then
		return false, "One riddle a day, climber. Come back tomorrow.", price
	end
	if (r.bank or 0) < price then
		return false, string.format("That riddle costs %d gold, and your bank holds less.", price), price
	end
	return true, nil, price
end

-- Pure: her offer for a list of secrets (names and prices only: the riddle is what is being sold)
function SpireBroker.offerLine(offers, boughtToday)
	if #offers == 0 then
		return "I have nothing for you on this floor that you could not read on my {list} already."
	end
	local parts = {}
	for _, s in ipairs(offers) do
		table.insert(parts, string.format("%s (%d gold)", s.name, SpireBroker.price(s)))
	end
	local line = "Riddles, one a day, the gold from your bank: " .. table.concat(parts, ", ") .. ". Say {buy} and the name."
	if (boughtToday or 0) >= SpireBroker.DAILY then
		line = line .. " Not today, though: you have had yours."
	end
	return line
end

-- Pure: the day a purchase counts for (the server's calendar day)
function SpireBroker.today(t)
	return os.date("%Y%m%d", t or os.time())
end

-- Pure: one line of context for the AI (no bars, no line breaks, nothing over 400 letters)
function SpireBroker.field(text)
	return ((tostring(text or "")):gsub("[|\r\n]", " "):sub(1, 400))
end

-- Pure: what the AI may know for this conversation (design "What the AI may see"): the character's name and floor,
-- names of the secrets they found, the public board (name, floor, seller), and the names and prices on the table.
-- No riddle text at all (Claude's call, stricter than the design, which also gave it the riddles: a model that never
-- read a riddle cannot explain one or give a plainer hint), and never a secret's place, trigger or reward.
-- c = { name, lang, floor, found = { names }, board = { { name, floor, by } }, offers = { secrets } or nil }
function SpireBroker.context(c)
	local F = SpireBroker.field
	local out = { "LANG|" .. F(c.lang or "en"), "NAME|" .. F(c.name), "FLOOR|" .. tostring(c.floor or 1) }
	if c.reached then
		table.insert(out, "REACHED|" .. tostring(c.reached))
	end
	for _, n in ipairs(c.found or {}) do
		table.insert(out, "FOUND|" .. F(n))
	end
	for i, b in ipairs(c.board or {}) do
		if i > SpireBroker.MAX_BOARD then
			break
		end
		table.insert(out, string.format("BOARD|%s|%d|%s", F(b.name), b.floor or 1, F(b.by)))
	end
	for _, s in ipairs(c.offers or {}) do
		table.insert(out, string.format("OFFER|%s|%d", F(s.name), SpireBroker.price(s)))
	end
	if c.boughtToday then
		table.insert(out, "BOUGHT_TODAY|" .. tostring(c.boughtToday))
	end
	return table.concat(out, "\n")
end

-- ---------------------------------------------------------------- the character's records
local function store(player)
	return player:kv():scoped("spirebound-broker")
end

function SpireBroker.boughtToday(player, now)
	local s = store(player)
	return s:get("day") == SpireBroker.today(now) and (s:get("count") or 0) or 0
end

function SpireBroker.floorOf(player)
	local f = Floors and Floors.at and Floors.at(player:getPosition()) or 0
	return f > 0 and f or 1 -- the floor she stands on (Claude's call: she sells the buyer's current floor)
end

-- The highest floor this character has stood on (Jay, 2026-12-23: a floor stays hidden until it is unlocked). Vesper
-- names no secret of a floor above it, on her board, to the AI or in the news of a sale.
function SpireBroker.reachedOf(player)
	local r = SpirePortals and SpirePortals.reached and SpirePortals.reached(player) or 1
	return math.max(r, SpireBroker.floorOf(player))
end

-- Pure: may someone who reached floor `reached` hear of a secret on floor `floor`?
function SpireBroker.mayKnow(floor, reached)
	return (floor or 1) <= (reached or 1)
end

function SpireBroker.offersFor(player)
	return SpireBroker.offers(SpireSecrets.list, SpireBroker.floorOf(player),
		function(id) return SpireSecrets.hasFound(player, id) end,
		function(id) return SpireSecrets.holdsRiddle(player, id) end,
		SpireSecrets.publicBy)
end

-- The sale itself: the gold leaves the bank, the riddle goes into the Journal (as a message bottle's does), the day's
-- count goes up. Returns ok and the line she says.
function SpireBroker.buy(player, name, now)
	now = now or os.time()
	local s = SpireBroker.byName(SpireSecrets.list, name)
	local ok, why, price = SpireBroker.check({
		secret = s, floor = SpireBroker.floorOf(player),
		found = s and SpireSecrets.hasFound(player, s.id), held = s and SpireSecrets.holdsRiddle(player, s.id),
		publicBy = s and SpireSecrets.publicBy(s.id), bank = player:getBankBalance(), boughtToday = SpireBroker.boughtToday(player, now) })
	if not ok then
		return false, why
	end
	player:setBankBalance(player:getBankBalance() - price)
	SpireSecrets.heldRiddles(player):set(s.id, now)
	local st = store(player)
	local today = SpireBroker.today(now)
	st:set("count", (st:get("day") == today and (st:get("count") or 0) or 0) + 1)
	st:set("day", today)
	player:kv():scoped("spirebound-broker-bought"):set(s.id, now)
	if SpireArbiter and SpireArbiter.noteMoney then
		pcall(SpireArbiter.noteMoney, now, "out", "riddles", price) -- a gold sink in the Arbiter's ledger
	end
	if SpireSave and SpireSave.now then
		SpireSave.now("riddle bought") -- the gold and the riddle are never lost to a crash
	end
	logger.info("[Spirebound] {} bought the riddle of {} for {} gold", player:getName(), s.id, price)
	return true, string.format("%d gold from your bank, and a whisper for you: \"%s\" Your Journal keeps it.", price, s.hint)
end

-- The context for this player now (the offer only while it is on the table)
function SpireBroker.contextFor(player, now)
	now = now or os.time()
	local found = {}
	for _, s in ipairs(SpireSecrets.foundList(player)) do
		table.insert(found, s.name)
	end
	local board = {}
	local reached = SpireBroker.reachedOf(player)
	for _, s in ipairs(SpireSecrets.list) do
		local by = SpireSecrets.publicBy(s.id)
		if by and SpireBroker.mayKnow(s.floor, reached) then
			table.insert(board, { name = s.name, floor = s.floor, by = by })
		end
	end
	local at = SpireBroker.offeredAt[player:getGuid()]
	local offers = (at and now - at <= SpireBroker.OFFER_SECONDS) and SpireBroker.offersFor(player) or nil
	return SpireBroker.context({ name = player:getName(), lang = SpireI18n and SpireI18n.langOf(player) or "en",
		floor = SpireBroker.floorOf(player), reached = reached, found = found, board = board, offers = offers,
		boughtToday = SpireBroker.boughtToday(player, now) })
end
