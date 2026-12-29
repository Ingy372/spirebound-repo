-- "Know Your Town" (Jay, 2026-12-28: "i want a beginner quest that shows the player around. they will have to visit
-- everyone who is important npc wise ... i want the last npc on the list to be the taskmaster. the player will have to
-- accept a task for the ratwarren and rhen gives verbal directions on how to get there"). Who is on it is the lead's call.
-- Doorwarden Elka (npc/doorwarden_elka.lua) gives it in the room after Bramblejaw. Each stop, on "hi", says in a few
-- words what it is for; any order counts, Rhen comes last, and it ends when his Field Rat task is taken.
-- auto: no giver offers it as an ordinary quest (Elka does, or "tour" said to anyone on it).
-- kind = "tour": the kill storage holds who has been seen, one bit a stop. The game side: scripts/spirebound/tour.lua.
-- Every line here has its Portuguese and Spanish in tools/i18n_tour.py.
SpireTownTour = SpireTownTour or {}
local T = SpireTownTour

T.ID, T.ELKA, T.LAST, T.TASK = "q1_tour", "Doorwarden Elka", "Taskmaster Rhen", "t1_fieldrat"
T.STOPS = {
	{ name = "Banker Tolliver",
		next = "Next: Banker Tolliver, up either stair in the Hearth, at the west counter.",
		say = "On the tour, are you? I keep your gold. Say {deposit all} after a hunt: what's in the bank can't be lost when you fall, and shops take payment straight from it. The lockers around us are your depot." },
	{ name = "Trader Osric",
		next = "Next: Trader Osric, at the counter beside the banker.",
		say = "New, eh? Remember this counter: I buy what monsters drop, old weapons, furs, gems. Fill your bag, come up here, say {trade} and sell. That is how most climbers pay for their potions." },
	{ name = "Merchant Wenna",
		next = "Next: Merchant Wenna, in the first shop on the south side of the avenue, out of the Hearth's west door.",
		say = "Welcome! General goods: rope, shovel, food, fishing gear. Never go into a cave without a rope and a shovel. Say {trade} to look, and if you're ever lost, ask me where to {hunt}." },
	{ name = "Quartermaster Bryn",
		next = "Next: Quartermaster Bryn, in the shop beside Wenna's.",
		say = "This is the stop that keeps you alive. Health potions, mana potions, arrows and bolts: say {trade}. Carry a few on every hunt, and drink before you're nearly dead, not after." },
	{ name = "Armorer Hesta",
		next = "Next: Armorer Hesta, in the building across the avenue from Bryn.",
		say = "Armour, helmets, boots and shields, and I buy them too: say {trade}. Look at what you're wearing after every hunt. Better armour saves you more potions than anything else." },
	{ name = "Weaponsmith Garrick",
		next = "Next: Weaponsmith Garrick, in the shop beside Hesta's.",
		say = "Weapons for every path: say {trade}. The part most people miss: bring me Hearth Shards and I'll {upgrade} the weapon or armour you already have. Type !upgrade anywhere to see your next step." },
	{ name = "Archivist Maren",
		next = "Next: Archivist Maren, back inside the Hearth, at the Monument in the north-west.",
		say = "A new name for my records. I keep the tower's story: a company climbed before you, and never came back. When you have a few levels, ask me for a {quest} and we'll find out why. It's the main story of this floor." },
	{ name = "Priest Odran",
		next = "Next: Priest Odran, in the temple just north of the Hearth.",
		say = "Peace, climber. If you limp home hurt, say {heal}. My {blessings} make death cost you less, and once you know your way you can buy them anywhere in town by typing !bless." },
	{ name = "Captain Dorrow",
		next = "Next: Captain Dorrow, at the north gate, straight up the road from the temple.",
		say = "So you're the new one. I hold this gate. When you've grown a little, come back and ask me for a {weapon} from the barracks: it's free and it's yours. I have paid work too: ask about a {quest}." },
	{ name = "Taskmaster Rhen",
		next = "Last stop: Taskmaster Rhen, in the Hunters' Hall, the stone building south-east of the temple.",
		say = "Seen everyone? Good, then let's get you hunting. I pay gold, experience and task points for monsters brought down. Your first job is rats: pick Field Rat in the task window, or just say {field rat}." },
}
T.NOT_YET = "You're early. See the others on your list first, then come back to me for your first hunt."
T.BUSY = "Seen everyone? Good. You already have a task, though: finish it or say {cancel}, then take {field rat} for the Ratwarren."
T.DIRECTIONS = "The Ratwarren. Walk back to the Hearth and out of its west door. Follow the avenue straight west, through the west gate, and stay on the road for about 25 steps. The way in is on your right, on the north side of the road. Nobody can attack you in there but rats. Say {ratwarren} to hear this again."
T.LOG_LAST = "Take the Field Rat task from Taskmaster Rhen in the Hunters' Hall, the stone building south-east of the temple."
T.DONE = "You know your town now! The tour is finished, and the Ratwarren is marked on your map."
T.STARTED = "The tour is in your quest log, and everyone on it is marked on your map. Say hi to each of them."

table.insert(SpireQuests.list, { id = T.ID, floor = 1, side = true, auto = true, kind = "tour", name = "Know Your Town", giver = T.ELKA,
	storage = 50240, killStorage = 50241, count = #T.STOPS, reward = { exp = 300, gold = 200 },
	offer = "", step = "Say tour to any shopkeeper on Hearthgate's west avenue to be shown round the town.", report = T.LOG_LAST, thanks = T.DONE })

function T.quest()
	return SpireQuests.get(T.ID)
end

-- Pure: the stop with this name (its number, or nil)
function T.index(name)
	for i, s in ipairs(T.STOPS) do
		if s.name == name then
			return i
		end
	end
end

-- Pure: has stop i been seen in this mask?
function T.seen(mask, i)
	return math.floor(math.max(0, mask) / 2 ^ (i - 1)) % 2 == 1
end

-- Pure: the mask with stop i seen
function T.see(mask, i)
	mask = math.max(0, mask)
	return T.seen(mask, i) and mask or math.floor(mask + 2 ^ (i - 1))
end

-- Pure: how many stops this mask has seen
function T.count(mask)
	local n = 0
	for i = 1, #T.STOPS do
		if T.seen(mask, i) then
			n = n + 1
		end
	end
	return n
end

-- Pure: the first stop not seen yet, in walking order (nil: all of them)
function T.nextStop(mask)
	for i = 1, #T.STOPS do
		if not T.seen(mask, i) then
			return i
		end
	end
end

-- Pure: the quest-log line: how many are done and who is next, with where they stand
function T.stepLine(mask)
	local i = T.nextStop(mask)
	return string.format("Tour of Hearthgate: %d of %d.", T.count(mask), #T.STOPS) .. " " .. (i and T.STOPS[i].next or T.LOG_LAST)
end

function T.state(player)
	return SpireQuests.state(player, T.quest())
end

function T.mask(player)
	return math.max(0, player:getStorageValue(T.quest().killStorage))
end
