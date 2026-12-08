-- Floor 2's twelve secrets as real places (roadmap HL6). The places are built by maps/floor2_secrets.py, the doing is
-- scripts/spirebound/floor2_secrets.lua. GM notes: what is below never goes into anything a player reads; the riddles
-- are the only way in (Jay, 2026-11-27: "the only hints i want for the secrets need to be coded in thick riddles").
--
-- The rows in floor_content.lua are generated (tools/gen_floor_content.py); these replace their names, riddles and
-- rewards. `act` = found by doing something at the place (the script records it), not by stepping on a tile, so the
-- step trigger of lib/spirebound/secrets.lua leaves it alone. Every secret also pays the floor's purse once per account
-- (2,333 gold on Floor 2); what is below is what the character keeps, inside tools/economy_floor2.py's supply sizes.
SpireFloor2Secrets = SpireFloor2Secrets or {}
local F = SpireFloor2Secrets

F.ROWS = {
	f2s1 = { name = "Dry Cistern", tier = "large", reward = { title = "Cistern Delver", items = { { 236, 5 } } },
		hint = "Where the townsfolk stand and haggle, one stone is thirstier than the rest. The water left long ago. The room it filled did not, and a spade still remembers the way down." },
	f2s2 = { name = "Strider Nest", tier = "large", reward = { title = "Ropewalker" },
		hint = "The swift ones run where the carts run. Their mothers never did. A stone island stands beside the folded herd, and an old climber left his iron in its face. Bring a rope, and wake the nest." },
	f2s3 = { name = "Kneeling Stones", tier = "medium", reward = { items = { { 237, 5 } } },
		hint = "The faithful wore the stones smooth with their palms: one hollow for the first who knelt, five for the last. Wear them a little more, in the order they knelt, and the ring will remember." },
	f2s4 = { name = "Lost Lamb", tier = "medium", reward = { title = "Shepherd" },
		hint = "Something small is crying for a herd it will never see again. Walk beside it where it wanders, as slowly as it does, and the land will fold open for you both." },
	f2s5 = { name = "Rotten Lip", tier = "small", reward = { title = "Edgewalker" },
		hint = "Someone painted a warning where the land gives up. Warnings are for the careful. Be the other kind, once." },
	f2s6 = { name = "Bone Chime", tier = "medium", reward = { items = { { 236, 5 } } },
		hint = "The wind plays an instrument made from the last herd that stayed too long. Play it yourself, three times, and see who comes to listen." },
	f2s7 = { name = "Hollow Bull", tier = "large", reward = { items = { { 237, 5 }, { 236, 5 } } },
		hint = "A great one lay down in the burnt ground and was eaten from the inside out, until only its shape was left. Something lives in that shape now. Crawl in anyway." },
	f2s8 = { name = "Barn Pedlar", tier = "medium", reward = { text = "The pedlar winks. \"You found me, so you'll find me again. I'm here when the barn is.\"" },
		hint = "A trader who pays no rent keeps no hours and no roof. Look behind where the animals sleep and the people do not, and bring coin." },
	f2s9 = { name = "Blazed Firs", tier = "large", reward = { title = "Blaze-Follower", items = { { 236, 5 }, { 237, 5 } } },
		hint = "One tree in a thousand wears a scar on purpose, and the scar points to the next. Whoever cut them wanted to be followed, but only by the patient: at the last one, wait." },
	f2s10 = { name = "Herd Pictures", tier = "small",
		reward = { text = "Under the herd, painted smaller and in black, a shape of fog with too many eyes stands at the edge of a wood. The painter drew it coming down out of the sky." },
		hint = "Someone drew the herd on stone before anyone climbed this high. The pictures sleep in the dark. Bring them a little fire." },
	f2s11 = { name = "Fallen Colours", tier = "small", reward = { keepsake = "fallen_colours" },
		hint = "An army that lost its war left its colours folded under canvas that gave up standing. Lift what has fallen." },
	f2s12 = { name = "Creaking Plank", tier = "small", reward = { items = { { 236, 3 } } },
		hint = "Count your steps where ropes hold the wood over nothing. Whoever built it hid something under the step that creaks." },
}

-- the rules' numbers (the script uses them; tests read them)
F.KNEEL_WINDOW = 120          -- seconds to touch all five worn stones
F.CHIME_STRIKES = 3           -- strikes that make the chime ring out
F.CHIME_WINDOW = 20           -- seconds they must fall within
F.REST = 600                  -- the chime's listener, the nest and the carcass's wasps come again after 10 minutes
F.BLAZE_WAIT = 8              -- seconds to wait beside the last fir
F.LAMB_STEP_MS = 1100         -- the lamb's pace: one tile in 1.1 seconds (slower than anyone walks)
F.LAMB_NEAR = 3               -- it walks on only while its follower is this close
F.LAMB_ALONE = 20             -- seconds alone before it goes back to the fold
F.FALL_SHARE = 0.15           -- the fall off the rotten lip costs this share of your health (never kills)
F.PEDLAR = "Pedlar Ysolde"
F.LAMB = "Lost Lamb"

SpireKeepsakes = SpireKeepsakes or {}
if SpireKeepsakes.add then
	SpireKeepsakes.add({ id = "fallen_colours", name = "Fallen Colours", item = 24415,
		text = "A keepsake: the folded colours of an army nobody on the Highlands remembers." })
end

-- Replace the generated rows' names, riddles and rewards (called once the generated list is loaded)
function F.apply(list)
	local n = 0
	for _, s in ipairs(list) do
		local row = F.ROWS[s.id]
		if row then
			s.name, s.tier, s.hint, s.reward, s.act = row.name, row.tier, row.hint, row.reward, true
			n = n + 1
		end
	end
	return n
end

-- Pure: the kneeling stones. `done` = how many were touched in order so far, `k` = the stone touched (its hollows,
-- 1-5). Returns the new count (0 when out of order: the ring forgets) and whether the fifth was just touched.
function F.kneel(done, k)
	if k == done + 1 then
		return k, k == 5
	end
	return (k == 1) and 1 or 0, false
end

-- Pure: the chime. `times` = the strike times kept so far, `now` = this strike. Returns the times still inside the
-- window (this one included) and whether the chime rang out (CHIME_STRIKES of them inside CHIME_WINDOW).
function F.strike(times, now)
	local kept = {}
	for _, t in ipairs(times or {}) do
		if now - t < F.CHIME_WINDOW then
			table.insert(kept, t)
		end
	end
	table.insert(kept, now)
	if #kept >= F.CHIME_STRIKES then
		return {}, true
	end
	return kept, false
end

-- Pure: the fall's damage for a character with this much maximum health and health now (never below 1 health)
function F.fallDamage(maxHealth, health)
	return math.max(0, math.min(math.floor(maxHealth * F.FALL_SHARE), health - 1))
end
SpireFloor2Secrets.apply(SpireSecrets.list)
