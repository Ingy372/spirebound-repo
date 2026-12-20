-- The "Next upgrade" window (gear progression spec 4.7): a Journal tab, `!upgrade`, and a reminder at login.
-- SpireUpgrade.lines(view) is pure; SpireUpgrade.viewFor(player) gathers the view from the game.
SpireUpgrade = SpireUpgrade or {}

local GRADE_WHERE = {
	rough = "any Floor 1 hunting ground",
	cut = "Wolf Copse and harder grounds",
	flawless = "Grey Alpha, Bandit Captain, Old Watchtower",
}

local function nextTier(view)
	local w = view.weapon
	if not w or w.shop or w.tier >= SpireGearData.MAX_TIER then
		return nil
	end
	local cost = SpireGearData.TIER_COST[w.tier + 1]
	local id = SpireGearData.tokens[w.floor][cost.grade]
	return { tier = w.tier + 1, grade = cost.grade, gold = cost.gold * w.floor, names = SpireGearData.tokenNames[id][2],
		have = (view.shards or {})[cost.grade] or 0 }
end

local function firstUndone(view, ready)
	for _, s in ipairs(view.steps or {}) do
		if not s.done and (not ready or (s.level or 0) <= view.level) then
			return s
		end
	end
end

-- Pure: the one sentence at the top of the window
function SpireUpgrade.nextLine(view)
	for _, s in ipairs(view.steps or {}) do
		if s.key == "weapon" and not s.done and view.level < (s.level or 10) then
			return string.format("Reach level %d, then %s.", s.level or 10, s.where)
		end
	end
	if view.style and view.style.choiceReady and view.style.options then
		return "Next: choose " .. table.concat(view.style.options, " or ") .. ". Your class trainer runs the Path Trial for each, then you choose (say calling to them)."
	end
	local step = firstUndone(view, true)
	local t = nextTier(view)
	if step then
		-- NF6: a tier Garrick would make right now comes first, then the quest step, in one line
		if t and t.have >= SpireGearData.SHARDS_PER_TIER and view.level >= SpireGear.levelFor(view.weapon.floor, t.tier) then
			return string.format("Next: tier %d is ready at Weaponsmith Garrick (%d %s, %d gold); then %s.", t.tier,
				SpireGearData.SHARDS_PER_TIER, t.names, t.gold, step.where)
		end
		return "Next: " .. step.where .. "."
	end
	if t then
		local need = SpireGearData.SHARDS_PER_TIER - t.have
		if need <= 0 then
			return string.format("Next: take %d %s and %d gold to Weaponsmith Garrick: tier %d.", SpireGearData.SHARDS_PER_TIER, t.names, t.gold, t.tier)
		end
		return string.format("Next: collect %d more %s for tier %d (%s).", need, t.names, t.tier, GRADE_WHERE[t.grade])
	end
	local later = firstUndone(view, false)
	if later then
		return string.format("Next: from level %d, %s.", later.level or 0, later.where)
	end
	return "Floor 1 is done. Next: Floor 2's new weapons, or keep raising this one's familiarity."
end

-- Pure: the familiarity bar (P10, FLOOR1_REVIEW.md F1-41): "FAMILIARITY [######----] 60% to level 4"
function SpireUpgrade.famBar(fam, pct)
	if not pct then
		return "FAMILIARITY [##########] 10/10, mastered"
	end
	local filled = math.floor(pct / 10)
	return string.format("FAMILIARITY [%s%s] %d%% to level %d (kills with this weapon raise it)",
		string.rep("#", filled), string.rep("-", 10 - filled), pct, fam + 1)
end

-- Pure: the weapon-quality line (QA5, spec 7), shown only for a Spirebound class weapon (after the level 10 weapon)
function SpireUpgrade.qualityLine(w)
	if not w or w.shop or not w.quality then
		return nil
	end
	if w.quality == "poor" or w.quality == "average" then
		return "QUALITY  a finer copy drops on Wolf Copse and harder grounds (Garrick can {refine} too)"
	elseif w.quality == "fine" then
		return "QUALITY  Masterwork: only the Spire's most dangerous creatures carry one"
	end
	return "QUALITY  Masterwork: the best steel there is"
end

-- ---------------------------------------------------------------- AR3: your class's ladders
-- (Armoury spec 4.3: "the Next upgrade window lists the ladder for your class and kind, with the next rung marked")
local LADDER_ORDER = { "sword", "axe", "club", "bow", "crossbow", "thrown", "arrow", "bolt", "wand", "rod",
	"helmet", "body", "legs", "boots", "shield", "spellbook" }
local LADDER_TITLE = { sword = "SWORDS", axe = "AXES", club = "CLUBS", bow = "BOWS", crossbow = "CROSSBOWS", thrown = "THROWN",
	arrow = "ARROWS", bolt = "BOLTS", wand = "WANDS", rod = "RODS", helmet = "HEAD", body = "BODY", legs = "LEGS", boots = "FEET",
	shield = "SHIELD", spellbook = "SPELLBOOK" }
local RUNG_ORDER = { starter = 1, common = 2, quest = 3, uncommon = 4, named = 5, rare = 6 }
local MELEE = { sword = true, axe = true, club = true }

local function rungKey(r)
	return r.level * 10 + (RUNG_ORDER[r.rung] or 0)
end

-- Pure: for each kind your class uses, the best piece you can wield at your level and the next rung above it.
-- Returns { { title, now = row or nil, next = row or nil } } in the window's order. Our own pieces still without a
-- picture (AR5) are never "best for your level" (nobody has one yet), but can be the next rung, marked coming soon.
function SpireUpgrade.ladder(voc, level, rows, maxFloor)
	local groups, order = {}, {}
	for _, r in ipairs(rows or SpireGearData.ladder or {}) do
		local mine = (r.floor or 1) <= (maxFloor or 1) -- AR4: a floor's ladder shows once that floor is open
		local forMe = false
		for _, c in ipairs(r.classes or {}) do
			forMe = forMe or c == voc
		end
		mine = mine and forMe
		if mine then
			local key = r.kind .. ((MELEE[r.kind] and r.hands == 2) and "2" or "")
			if not groups[key] then
				groups[key] = { title = ((MELEE[r.kind] and r.hands == 2) and "TWO-HANDED " or "") .. (LADDER_TITLE[r.kind] or r.kind:upper()),
					kind = r.kind, two = MELEE[r.kind] and r.hands == 2 }
			end
			local g = groups[key]
			if r.item and r.level <= level then
				if not g.now or rungKey(r) > rungKey(g.now) then
					g.now = r
				end
			elseif (r.item and r.level > level) or (not r.item and r.level >= level) then
				if not g.next or rungKey(r) < rungKey(g.next) then
					g.next = r
				end
			end
		end
	end
	for _, kind in ipairs(LADDER_ORDER) do
		for _, key in ipairs({ kind, kind .. "2" }) do
			if groups[key] then
				table.insert(order, groups[key])
			end
		end
	end
	return order
end

-- Pure: the window's lines for the ladders
function SpireUpgrade.ladderLines(voc, level, rows, maxFloor)
	local L = {}
	for _, g in ipairs(SpireUpgrade.ladder(voc, level, rows, maxFloor)) do
		local now = g.now and string.format("%s (level %d)", g.now.name, g.now.level) or "nothing yet"
		local nxt = (maxFloor or 1) >= 2 and "Top of the open floors' ladder." or "Top of Floor 1's ladder: Floor 2 goes on."
		if g.next and g.next.item then
			nxt = string.format("NEXT: %s at level %d. %s.", g.next.name, g.next.level, g.next.where)
		elseif g.next then
			nxt = string.format("NEXT: %s at level %d (one of our own, coming soon).", g.next.name, g.next.level)
		end
		table.insert(L, string.format("  %s  best for your level: %s. %s", g.title, now, nxt))
	end
	return L
end

-- Pure: every line of the window
function SpireUpgrade.lines(view)
	local L = { SpireUpgrade.nextLine(view), "" }
	local w = view.weapon
	if w then
		local extra = w.shop and "  (shop starter gear: cannot be upgraded)" or
			string.format("  tier %d/%d  familiarity %d/10  %+d%% damage%s", w.tier, SpireGearData.MAX_TIER, w.fam,
				math.floor(((w.power or 1) - 1) * 100 + 0.5), w.awakened and "  awakened" or "")
		table.insert(L, "WEAPON  " .. w.name .. extra)
		if not w.shop then
			table.insert(L, SpireUpgrade.famBar(w.fam, w.famPct))
		end
		local q = SpireUpgrade.qualityLine(w)
		if q then
			table.insert(L, q)
		end
		if not w.held then
			table.insert(L, "      not in your hand: hold it, or familiarity and Mastery stop growing")
		end
	elseif view.weaponLost then
		table.insert(L, "WEAPON  lost: Weaponsmith Garrick can {replace} it (say replace)")
	else
		table.insert(L, "WEAPON  none yet: Captain Dorrow gives one at level 10")
	end
	local a = view.armour
	table.insert(L, a and string.format("ARMOUR  %s  tier %d/%d", a.name, a.tier, SpireGearData.MAX_TIER)
		or "ARMOUR  none yet: Iron for the Stair (Hunter Brannoch) makes yours")
	local sh = view.shards or {}
	table.insert(L, string.format("SHARDS  rough %d, cut %d, flawless %d", sh.rough or 0, sh.cut or 0, sh.flawless or 0))
	table.insert(L, "")
	if view.voc and view.voc >= 1 and view.voc <= 4 and SpireGearData.ladder then -- AR3
		table.insert(L, "YOUR LADDERS  (the best you can wield now, and the next rung)")
		for _, line in ipairs(SpireUpgrade.ladderLines(view.voc, view.level or 1, nil, view.maxFloor)) do
			table.insert(L, line)
		end
		table.insert(L, "")
	end
	table.insert(L, "FLOOR 1 PATH")
	local marked = false
	for _, s in ipairs(view.steps or {}) do
		table.insert(L, (s.done and "[x] " or "[ ] ") .. s.text)
		if not s.done and not marked then
			marked = true
			table.insert(L, "      " .. s.where)
		end
	end
	table.insert(L, "")
	local st = view.style
	if st then
		table.insert(L, string.format("STYLE  %s %d/10", st.stageName, st.level))
		if not (w and w.held) and (view.level or 0) >= SpireGear.MAIN_LEVEL then
			table.insert(L, "      Mastery only grows while you hold your class's barracks weapon")
		end
		if st.choiceReady and st.options then
			table.insert(L, "      choice ready: " .. table.concat(st.options, " or ") .. " (your class trainer: say calling)")
		elseif st.stanceOpen then
			table.insert(L, "      stance: " .. (st.stance or "none") .. " (try a path free until Mastery 10: say !style)")
		end
	end
	if #(view.trophies or {}) == 0 then
		table.insert(L, "TROPHIES  none found yet")
	else
		table.insert(L, "TROPHIES  " .. table.concat(view.trophies, ", "))
	end
	return L
end

-- For tests and previews: the Floor 1 steps, none done
function SpireUpgrade.sampleSteps()
	local out = {}
	for _, s in ipairs(SpireClimb.FLOOR1) do
		table.insert(out, { key = s.key, level = s.level, text = s.text, where = s.where, done = false })
	end
	return out
end

-- ---------------------------------------------------------------- from the game
function SpireUpgrade.viewFor(player)
	local view = { level = player:getLevel(), steps = {}, trophies = {}, voc = player:getVocation():getBaseId(),
		maxFloor = (Floors and Floors.isOpen and Floors.isOpen(2)) and 2 or 1 }
	local item = SpireGear.mainWeapon(player) or SpireGear.floorWeapon(player, 1)
	local s = item and SpireGear.state(item)
	if s then
		view.weapon = { name = item:getName(), floor = s.floor, tier = s.tier, fam = s.fam, awakened = s.awakened, quality = s.quality,
			shop = s.shop, power = SpireGear.power(s), famPct = not s.shop and SpireGear.famProgress(s.famPoints, s.floor) or nil }
		local held, hd = SpireGear.mainWeapon(player)
		view.weapon.held = held ~= nil and hd.vocation == player:getVocation():getBaseId()
	elseif SpireGear.earnedMain and SpireGear.earnedMain(player, 1) then
		view.weaponLost = true
	end
	for _, it in ipairs(SpireGear.carried(player)) do
		local d = SpireGear.defOf(it)
		if d and d.kind == "armour" and not view.armour then
			view.armour = { name = it:getName(), tier = SpireGear.state(it).tier }
		end
	end
	local floor = view.weapon and view.weapon.floor or 1
	view.shards = {}
	for grade, id in pairs(SpireGearData.tokens[floor]) do
		view.shards[grade] = player:getItemCount(id)
	end
	for _, st in ipairs(SpireClimb.FLOOR1) do
		table.insert(view.steps, { key = st.key, level = st.level, text = st.text, where = st.where, done = st.done(player) })
	end
	local v = SpireStyle.get(player)
	view.style = { stageName = SpireStyle.stageName(v), level = v.level, choiceReady = v.choiceReady,
		stance = v.stance and SpireStyle.name(v.voc, v.stance) or nil,
		stanceOpen = not v.path and not v.choiceReady and SpireStyle.canStance(v.voc, v.points, nil, (SpireGearData.style[v.voc] or { paths = { {} } }).paths[1].key) }
	if v.options then
		view.style.options = {}
		for _, o in ipairs(v.options) do
			table.insert(view.style.options, o.name)
		end
	end
	if SpireTrophies and SpireTrophies.foundNames then
		view.trophies = SpireTrophies.foundNames(player)
	end
	return view
end
