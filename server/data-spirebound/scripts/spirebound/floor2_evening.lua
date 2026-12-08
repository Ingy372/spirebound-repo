-- Floor 2's evening (roadmap HL12; Claude's call, Jay can veto): three small things that happen on the Highlands at
-- nightfall, in the form of Floor 1's night lilies (scripts/spirebound/ground_features.lua): a clock looks at the
-- game's own night every 10 seconds and changes the world only when night falls or day breaks, so it costs nothing
-- in between.
--   The lamplighter          by day the Switchback's lamps stand unlit; at dusk they come on one by one from the
--                            West Gate up (named points f2_switchback_lamp_<i>, from maps/lighting.py).
--   The herd at the Hornwater at dusk a herd of roe comes down to drink on the lake's bank (f2_dusk_drink, from
--                            maps/floor2_herds.py) and goes back up at dawn. Shy and harmless like every herd.
--   The herders' fire        the herders' camp fire (f2_herders_camp) is cold by day and lit at dusk; at night the
--                            herders share their supper with whoever uses the fire: a ham and one of their tales, once
--                            a night.
SpireF2Evening = SpireF2Evening or { night = nil, roe = {} }
local E = SpireF2Evening
E.LAMP_LIT, E.LAMP_UNLIT = 8660, 8659
E.FIRE_LIT, E.FIRE_COLD = 1996, 2001
E.FIRE_AID = 48470
E.ROE, E.ROE_COUNT = "Highland Roe", 5
E.LAMP_STEP_MS = 700
E.SUPPER_ITEM, E.SUPPER_COUNT = 3582, 1
E.SUPPER_EVERY = 40 * 60     -- a game night is about 22 real minutes: once a night, near enough
E.KV = "spirebound-f2evening"
E.TALES = {
	"\"The roe come down to the water every dusk, same bank, same hour. Old Wyn says they are counting themselves.\"",
	"\"A wether that strays past the Pass road never comes back. Something up on the mesas likes mutton.\"",
	"\"When the Bellwether's bell goes quiet, the whole herd stands still and listens. So should you.\"",
	"\"We light the Switchback for the climbers. Nobody lights the Downs for us. That is what the fire is for.\"",
	"\"Hurt one grouse and the whole covey goes up. Same with folk, if you ask me.\"",
	"\"My grandmother walked the herds up the First Climb. She said the tower was shorter then. She was joking. Mostly.\"",
}

local function P(p)
	return Position(p.x, p.y, p.z)
end

local function tell(center, range, text)
	if not center then
		return 0
	end
	local n = 0
	for _, c in ipairs(Game.getSpectators(P(center), false, true, range, range, range, range)) do
		c:sendTextMessage(MESSAGE_EVENT_ADVANCE, text)
		n = n + 1
	end
	return n
end

local function itemAt(pos, ids)
	local t = Tile(P(pos))
	if not t then
		return nil
	end
	for _, id in ipairs(ids) do
		local it = t:getItemById(id)
		if it then
			return it
		end
	end
end

-- ---------------------------------------------------------------- the lamplighter
function E.lampPoints()
	local out, i = {}, 1
	while WorldPoints["f2_switchback_lamp_" .. i] do
		table.insert(out, WorldPoints["f2_switchback_lamp_" .. i])
		i = i + 1
	end
	return out
end

-- Light (or put out) the Switchback's lamps. now = true: all at once (start-up, tests); otherwise one after another.
function E.lamps(lit, now)
	local pts = E.lampPoints()
	for i, p in ipairs(pts) do
		local function set()
			local it = itemAt(p, { E.LAMP_LIT, E.LAMP_UNLIT })
			if it and it:getId() ~= (lit and E.LAMP_LIT or E.LAMP_UNLIT) then
				it:transform(lit and E.LAMP_LIT or E.LAMP_UNLIT)
				if lit then
					P(p):sendMagicEffect(CONST_ME_FIREAREA)
				end
			end
		end
		if lit and not now then
			addEvent(set, i * E.LAMP_STEP_MS)
		else
			set()
		end
	end
	return #pts
end

-- ---------------------------------------------------------------- the herders' fire
function E.fireItem()
	local c = WorldPoints.f2_herders_camp
	if not c then
		return nil
	end
	for dy = -3, 1 do
		for dx = -2, 2 do
			local it = itemAt({ x = c.x + dx, y = c.y + dy, z = c.z }, { E.FIRE_LIT, E.FIRE_COLD })
			if it then
				return it
			end
		end
	end
end

function E.fire(lit)
	local it = E.fireItem()
	if not it then
		return false
	end
	local want = lit and E.FIRE_LIT or E.FIRE_COLD
	if it:getId() ~= want then
		it:transform(want)
		it = E.fireItem()
	end
	if it then
		it:setActionId(E.FIRE_AID)
	end
	return it ~= nil
end

-- Pure: may a character eat at the fire again (last = when it last did, nil = never)?
function E.supperDue(last, now)
	return last == nil or now - last >= E.SUPPER_EVERY
end

function E.supper(player, item)
	if item:getId() ~= E.FIRE_LIT then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The herders' fire is cold and the camp is out with the stock. They light it at dusk.")
		return false
	end
	local store = player:kv():scoped(E.KV)
	local now = os.time()
	if not E.supperDue(store:get("supper"), now) then
		player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The herders have fed you already tonight. \"Come back another evening, climber.\"")
		return false
	end
	store:set("supper", now)
	player:addItem(E.SUPPER_ITEM, E.SUPPER_COUNT)
	local tale = E.TALES[math.random(#E.TALES)]
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "The herders make room at the fire and hand you a share of their supper. One of them talks into the flames: " .. tale)
	return true
end

local fireUse = Action()
function fireUse.onUse(player, item, fromPosition, target, toPosition, isHotkey)
	E.supper(player, item)
	return true
end
fireUse:aid(E.FIRE_AID)
fireUse:register()

-- ---------------------------------------------------------------- the herd at the Hornwater
function E.drinkSpots(n)
	local c = WorldPoints.f2_dusk_drink
	local out = {}
	if not c then
		return out
	end
	for r = 0, 3 do
		for dx = -r, r do
			for dy = -r, r do
				if math.max(math.abs(dx), math.abs(dy)) == r and #out < n then
					local p = Position(c.x + dx, c.y + dy, c.z)
					local t = Tile(p)
					if t and t:getGround() and not t:hasProperty(CONST_PROP_BLOCKSOLID) and not t:hasFlag(TILESTATE_PROTECTIONZONE)
						and t:getCreatureCount() == 0 and not t:hasFlag(TILESTATE_FLOORCHANGE) then
						table.insert(out, p)
					end
				end
			end
		end
	end
	return out
end

function E.herd(up)
	if up then
		local made = 0
		for _, p in ipairs(E.drinkSpots(E.ROE_COUNT)) do
			local m = Game.createMonster(E.ROE, p, false, false)
			if m then
				table.insert(E.roe, m:getId())
				made = made + 1
			end
		end
		return made
	end
	local gone = 0
	for _, id in ipairs(E.roe) do
		local m = Monster(id)
		if m then
			m:getPosition():sendMagicEffect(CONST_ME_POFF)
			m:remove()
			gone = gone + 1
		end
	end
	E.roe = {}
	return gone
end

-- ---------------------------------------------------------------- the clock
-- The evening comes before the dark (Floor 2 first walk, 2026-12-08: the Switchback, the main road into town, was dark at
-- dusk, because the clock waited for the secrets' night at 20:00 while the light starts to fade at 18:00). The lamps, the
-- fire and the roe now come at 17:00 and go at 08:00, when the morning light is full (second walk: at 07:00 the road
-- was still in the dim orange of sunrise); a server that starts in those hours has
-- them lit at once (the first tick, E.night == nil).
E.DUSK_HOUR, E.DAWN_HOUR = 17, 8

function E.eveningHour(hour)
	return hour >= E.DUSK_HOUR or hour < E.DAWN_HOUR
end

function E.isNight()
	if E.forceNight ~= nil then
		return E.forceNight
	end
	return SpireSecrets and E.eveningHour(SpireSecrets.gameHour()) or false
end

-- Night falls (true) or day breaks (false). now = true: no staggering and no messages (start-up, tests).
function E.set(night, now)
	if E.night == night then
		return false
	end
	E.night = night
	pcall(E.lamps, night, now)
	pcall(E.fire, night)
	pcall(E.herd, night)
	if not now then
		local lamp = WorldPoints.f2_switchback_lamp_1
		if night then
			tell(lamp, 16, "Dusk: the lamplighter climbs the Switchback, and the lamps come on one by one.")
			tell(WorldPoints.f2_dusk_drink, 20, "Dusk: a herd of roe comes down out of the long grass to drink at the Hornwater.")
			tell(WorldPoints.f2_herders_camp, 14, "Dusk: the herders bank up their fire and set the pot on. There is room for one more.")
		else
			tell(lamp, 16, "Dawn: the lamplighter comes back down the Switchback, putting the lamps out.")
			tell(WorldPoints.f2_dusk_drink, 20, "Dawn: the roe drift back up into the long grass.")
			tell(WorldPoints.f2_herders_camp, 14, "Dawn: the herders smother the fire and go out with the stock.")
		end
	end
	return true
end

local clock = GlobalEvent("SpireF2EveningClock")
function clock.onThink(interval)
	E.set(E.isNight(), E.night == nil)
	return true
end
clock:interval(10000)
clock:register()
