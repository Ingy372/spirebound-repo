-- Floor 1 teasers for what is above (roadmap FU2; docs/superpowers/specs/2026-12-07-teasers-and-countdown-design.md).
-- Four closed establishments in Hearthgate whose keepers wait for a later floor, and four rare drops that cannot be
-- used yet. Numbers and item ids: tools/gen_teasers.py (lib/spirebound/teasers_data.lua). Nothing above Floor 1 is
-- built or switched on here, only named.
SpireTeasers = SpireTeasers or {}
local T = SpireTeasers
local D = SpireTeaserData

T.KV = "spirebound-keepers"           -- player kv: errand done (keeper key) and items shown ("shown_<teaser>")
T.forcedChance = nil                  -- tests only: every source kill drops its teaser

-- The tower's stage on Floor 1, from the floor record (no calendar: Jay, Q13)
function T.stageOf(rec)
	rec = rec or {}
	if rec.bossDeadAt then
		return "beaten"
	elseif rec.fieldBossDeadAt then
		return "unsealed"
	end
	return "sealed"
end

function T.stage()
	return T.stageOf(T.testRec or (SpireCamp and SpireCamp.testRec) or (Floors and Floors.get(1)) or {})
end

-- What each keeper says. about: their trade and the floor that brings it; stage lines: how they see the tower now.
T.TEXT = {
	stable = {
		greet = "Mind the hay, |PLAYERNAME|. Odell's Stable: stalls swept, water fresh, not a single horse. Ask me about the {stable}, or if you want an {errand}.",
		about = "Every stall in this stable is kept ready for beasts that don't live on this floor. The herds graze on Floor 2, up in the Highlands. Big, shaggy things, they say, that will carry a rider once tamed. When the stair opens, the first {mounts} come through my gate.",
		mounts = "Mounts: Floor 2's herds, tamed and ridden. Not one hoof of them on this floor. I've kept these stalls ready for longer than you've been climbing.",
		sealed = "The Gate Hound still guards the Pass and the labyrinth is shut. My stalls will wait a while yet.",
		unsealed = "The labyrinth is open! The Axe-Lord's hall is all that stands between this stable and Floor 2's herds. Push, climber. I can almost smell them.",
		beaten = "The Axe-Lord is down and the stair stands open. Any day now the first beasts come down from the Highlands. Floor 2 brings the mounts, and my stalls are ready.",
		errand = "The stalls must smell like a stable or the beasts won't settle when they come. Bring me ten pieces of {ham} for the hay racks. Will you? Say {yes} when you have them.",
		thanks = "That'll keep the racks sweet until the herds come. You're a Stablehand of Hearthgate now, as far as I'm concerned. Wear the name.",
		done = "You already did your part. The stalls thank you.",
		missing = "Ten pieces of ham, climber. Bristle Boars and Reed Snappers carry them.",
		item = "That bridle... look at the size of it! No horse in Hearthgate could wear that. That's for one of the Highland beasts, sure as stone. Keep it safe. When Floor 2 opens, you'll be the first with tack that fits.",
	},
	kennel = {
		greet = "Shh. |PLAYERNAME|, isn't it? The kennel's closed until there is someone to keep. Ask me about the {kennel}, or about an {errand}.",
		about = "I train companions: small beasts that follow a climber and fetch what falls. None of them live this low. The kennels open on Floor 3, and that's where I'll find my first litter. Until then I keep the runs clean and the bowls full of nothing. {pets}, that's my trade.",
		pets = "Pets: companions from Floor 3. They follow you, keep you company, fetch. Not on this floor, not yet.",
		sealed = "The Gate Hound sits on the Pass. Three heads and not one of them would make a good companion. We wait.",
		unsealed = "The labyrinth stands open now. Two more floors to my kennel's first litter. Every climber who goes up brings it closer.",
		beaten = "The Axe-Lord fell! One floor down, one to go before Floor 3 and its litters. Keep climbing for me.",
		errand = "The first litter will need something to chew. Wolf paws, five of them, from the Meadow Wolves. I keep them dried in a jar. Bring five and say {yes}?",
		thanks = "Lovely. They'll go in the jar for the first litter. You're a Friend of the Kennel, and the pups will know your smell.",
		done = "You've already filled my jar. The kennel won't forget.",
		missing = "Five wolf paws, please. Meadow Wolves south of Millcross carry them.",
		item = "Oh. Oh! Give it here... no, keep it, keep it warm. Feel that? Tapping. That is no bird's egg. Something from far above us laid it. When the kennels open on Floor 3, bring it to me before anyone else.",
	},
	harbour = {
		greet = "Harbour Office. No sailings today, |PLAYERNAME|, nor any day this floor. Ask me about the {harbour}, or if you're after an {errand}.",
		about = "There's no sea on Floor 1, only the river. But I have the charts, and the charts don't lie: on Floor 4 there's open water, islands, a coast. {boats} sail again up there, and someone has to keep the office open until then.",
		boats = "Boats: Floor 4 has water worth sailing, and islands no one has set foot on. Down here we have a river and a dry jetty.",
		sealed = "The Pass is shut and the labyrinth with it. Four floors to the sea. I'm a patient man.",
		unsealed = "The labyrinth's open, I hear. The first step of four toward open water. I'll oil the bell.",
		beaten = "The Axe-Lord's beaten and the stair stands open. Three floors to go before the sea. Every floor you climb is a league closer.",
		errand = "Mooring lines rot if nobody coils them. Three rope belts from the bandits will splice into a fine line for the jetty. Bring three and say {yes}.",
		thanks = "Good hemp, that. The jetty's ready for the first boat. Dry-Dock Sailor, that's what we call those who help here. You've earned it.",
		done = "My lines are coiled thanks to you. Nothing left to do but wait for the water.",
		missing = "Three rope belts. The Road Bandits wear them, and the crossbowmen on Smugglers' Ridge.",
		item = "Let me see that chart. Islands... a reef... a coast I've never charted. That's no water on this floor. Smugglers had this? Keep it, climber. When the boats sail on Floor 4, that chart is worth a ship.",
	},
	forge = {
		greet = "The Great Forge. Cold, as you see, |PLAYERNAME|. Ask me about the {forge}, or if you can run an {errand}.",
		about = "The weaponsmiths sharpen and temper. This forge was built for something else: metals that won't melt in any fire on this floor. It wakes on Floor 6, where the fire is hot enough. Until then it's my job to keep it from forgetting what it is. {the great forge} is all I've ever wanted to work.",
		["the great forge"] = "The great forge: on Floor 6 the fire burns hot enough to work star-iron and the metals the tower hoards. Down here, the furnace is cold as a grave.",
		sealed = "The Gate Hound guards the Pass. Six floors to my fire. I'll keep the bellows oiled.",
		unsealed = "The labyrinth's open. That's the first spark, climber. Five floors to go.",
		beaten = "The Axe-Lord's down. One floor climbed of the six. Keep going; I want to hear this furnace roar.",
		errand = "A forge forgets iron if it never feels it. Ten pieces of iron ore from the Burrow Moles, laid in the furnace, will keep its memory. Bring ten and say {yes}.",
		thanks = "There. Cold iron in a cold forge, but it remembers now. Keeper of the Cold Forge: that's you. Not many carry that name.",
		done = "You've fed the forge its iron. It remembers you.",
		missing = "Ten pieces of iron ore. The Burrow Moles dig them up in the hills.",
		item = "Star-iron. Fell with the shards, did it? Feel the weight. No fire on this floor will so much as warm it. Floor 6's forge could. Keep it. On the day this furnace lights, bring it to me and I'll make it sing.",
	},
}

-- keeper key for an NPC name
function T.keeperOf(npcName)
	for key, k in pairs(D.keepers) do
		if k.npc == npcName then
			return key
		end
	end
	return nil
end

function T.teaserOfKeeper(keeper)
	for key, t in pairs(D.teasers) do
		if t.keeper == keeper then
			return key, t
		end
	end
	return nil
end

local function store(player)
	return player:kv():scoped(T.KV)
end

function T.errandDone(player, keeper)
	return store(player):get(keeper) ~= nil
end

function T.giveTitle(player, title)
	player:kv():scoped("spirebound-titles"):set(title, os.time())
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, "You earned the title " .. title .. ".")
end

-- The errand: refuses without the items (nothing taken), pays once. Returns "done", "missing" or "thanks".
function T.doErrand(player, keeper)
	local k = D.keepers[keeper]
	if T.errandDone(player, keeper) then
		return "done"
	end
	if player:getItemCount(k.item) < k.count then
		return "missing"
	end
	if not player:removeItem(k.item, k.count) then
		return "missing"
	end
	store(player):set(keeper, os.time())
	T.giveTitle(player, k.title)
	return "thanks"
end

-- The keeper reacts to their teaser item (nothing is taken)
function T.showItem(player, keeper)
	local key, t = T.teaserOfKeeper(keeper)
	if not key or player:getItemCount(t.id) < 1 then
		return nil
	end
	store(player):set("shown_" .. key, os.time())
	return T.TEXT[keeper].item
end

local offered = {} -- player id -> keeper key while an errand is offered
if SpireCleanup then
	SpireCleanup.add(function(pid) offered[pid] = nil end)
end

local ITEM_WORDS = { egg = "egg", star_iron = "iron", bridle = "bridle", sea_chart = "chart" }

-- Talk entry for the four keeper NPCs (and the tests). handler:say(text, npc, player). Returns true when handled.
function T.talk(npc, handler, player, msg, npcName)
	local keeper = T.keeperOf(npcName)
	if not keeper then
		return false
	end
	local text = T.TEXT[keeper]
	local lower = msg:lower()
	if keeper == "stable" and SpireMounts and SpireMounts.odellLine then -- HL10: the stable is open once Floor 2 is
		local line = SpireMounts.odellLine(lower)
		if line then
			handler:say(line, npc, player)
			return true
		end
	end
	local pid = player:getId()
	local key, t = T.teaserOfKeeper(keeper)
	if lower:find("show", 1, true) or (ITEM_WORDS[key] and lower:find(ITEM_WORDS[key], 1, true)) then
		local line = T.showItem(player, keeper)
		if line then
			handler:say(line, npc, player)
		else
			handler:say("Show me what? If you ever find a " .. t.name .. ", I'd like to see it.", npc, player)
		end
		return true
	end
	if offered[pid] == keeper and (lower == "yes" or lower:find("^yes")) then
		offered[pid] = nil
		handler:say(text[T.doErrand(player, keeper)], npc, player)
		return true
	end
	if lower:find("errand", 1, true) or lower:find("job", 1, true) or lower:find("help", 1, true) or lower:find("quest", 1, true) then
		if T.errandDone(player, keeper) then
			handler:say(text.done, npc, player)
		else
			offered[pid] = keeper
			handler:say(text.errand, npc, player)
		end
		return true
	end
	local k = D.keepers[keeper]
	if lower:find(k.brings, 1, true) and text[k.brings] then
		handler:say(text[k.brings], npc, player)
		return true
	end
	if lower:find("floor", 1, true) or lower:find("tower", 1, true) or lower:find("news", 1, true) or lower:find("axe", 1, true) then
		handler:say(text[T.stage()], npc, player)
		return true
	end
	-- the trade word (stable, kennel, harbour, forge) or anything else: the keeper's story plus the tower's stage
	handler:say(text.about .. " " .. text[T.stage()], npc, player)
	return true
end

-- Pure: which teaser (key, row) a kill of this monster drops for this roll in [0, 1), or nil
function T.dropFor(monsterName, roll)
	for key, t in pairs(D.teasers) do
		if t.source == monsterName then
			local c = T.forcedChance or t.chance
			if roll < c then
				return key, t
			end
			return nil
		end
	end
	return nil
end

-- A kill: the teaser goes into the body, the finder hears it, the Arbiter's ledger notes it
function T.onDrop(monster, corpse, roll)
	if monster:getMaster() then
		return nil
	end
	local key, t = T.dropFor(monster:getName(), roll or math.random())
	if not key or not corpse or not corpse:isContainer() then
		return nil
	end
	corpse:addItem(t.id, 1)
	local owner = Player(corpse:getCorpseOwner())
	if owner then
		owner:sendTextMessage(MESSAGE_EVENT_ADVANCE, string.format("Something unusual lies in the remains: a %s. Nothing on this floor can use it. Look at it closely.", t.name))
	end
	if SpireArbiter and SpireArbiter.noteContent then
		SpireArbiter.noteContent(os.time(), "teaser", t.name)
	end
	return key
end
