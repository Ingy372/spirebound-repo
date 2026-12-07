-- Quivers (Jay's playtest, 2026-11-13: "there is no way to equip arrows for the ranger").
-- In this game version a bow or crossbow only fires arrows or bolts from a QUIVER worn in the shield hand; the old
-- arrow slot doesn't take them. Rangers get a quiver with their arrows inside it; Rangers made before this fix get
-- one at their next login. Fletcher Tamsin sells more.
SpireQuiver = { ID = 35562 }

function SpireQuiver.give(player, arrows)
	-- HB (2026-11-25): worn straight away when the shield hand is free, so a new Ranger's bow fires at once
	-- SpireGive ignores carrying weight: a low-level Ranger once lost the quiver to the floor (Grok session 3)
	local q = SpireGive.item(player, SpireQuiver.ID, 1, CONST_SLOT_RIGHT)
	local worn = player:getSlotItem(CONST_SLOT_RIGHT)
	local free = q ~= nil and worn ~= nil and worn:getId() == SpireQuiver.ID
	if q and arrows and arrows > 0 then
		SpireGive.into(q, 3447, arrows)
	end
	player:sendTextMessage(MESSAGE_EVENT_ADVANCE, (free and "Your quiver is on your shield hand: " or "Your arrows go in the quiver: wear the quiver in your shield hand, and ")
		.. "your bow fires from it. Fletcher Tamsin in Hearthgate sells more arrows and quivers.")
	return q
end

-- NF5 (second night run, checked in the client 2026-12-07): arrows bought from Fletcher Tamsin or Quartermaster Bryn
-- landed in the backpack, and the bow fires only from the quiver, so a new Ranger's bow fell silent with arrows in the
-- bag. Now ammunition bought from any shop goes on into the quiver worn in the shield hand (as much as fits).
SpireQuiver.AMMO = { [3447] = true, [3446] = true } -- arrows, bolts

-- Moves every stack of `id` out of `from` (a container, searched deeply) into `quiver`; returns how many moved
function SpireQuiver.stowFrom(from, quiver, id)
	local moved = 0
	for _ = 1, 20 do
		local stack
		for _, it in ipairs(from:getItems(true) or {}) do
			if it:getId() == id and it:getParent() ~= quiver then
				stack = it
				break
			end
		end
		if not stack then
			break
		end
		local n = stack:getCount()
		if not stack:moveTo(quiver) then
			break
		end
		moved = moved + n
	end
	return moved
end

-- After a purchase: the bought ammunition from the backpack into the worn quiver
function SpireQuiver.stow(player, id)
	if not SpireQuiver.AMMO[id] then
		return 0
	end
	local q = player:getSlotItem(CONST_SLOT_RIGHT)
	local bag = player:getSlotItem(CONST_SLOT_BACKPACK)
	if not (q and q:isContainer() and (q:getId() == SpireQuiver.ID or (WEAPON_QUIVER and ItemType(q:getId()):getWeaponType() == WEAPON_QUIVER)) and bag and bag:isContainer()) then
		return 0
	end
	return SpireQuiver.stowFrom(bag, q, id)
end

if Npc and Npc.sellItem and not SpireQuiver.sellWrapped then
	SpireQuiver.sellWrapped = true
	local sell = Npc.sellItem
	Npc.sellItem = function(npc, player, itemId, amount, ...)
		local r = { sell(npc, player, itemId, amount, ...) }
		if SpireQuiver.AMMO[itemId] then
			pcall(SpireQuiver.stow, player, itemId)
		end
		return unpack(r)
	end
end

local login = CreatureEvent("SpireQuiverLogin")
function login.onLogin(player)
	local s = player:kv():scoped("spirebound")
	if player:getVocation():getBaseId() == 3 and not s:get("quiverGiven") then
		s:set("quiverGiven", true)
		if player:getItemCount(SpireQuiver.ID) == 0 then
			SpireQuiver.give(player, 0)
		end
	elseif player:getVocation():getBaseId() == 3 and not s:get("quiverRepairS3") then
		-- Grok session 3: Rangers whose starter quiver fell on the Registrar's floor get one now, with arrows
		s:set("quiverRepairS3", true)
		if player:getItemCount(SpireQuiver.ID) == 0 and player:getItemCount(3447) == 0 then
			SpireGive.withRoom(player, function() SpireQuiver.give(player, 100) end)
		end
	end
	return true
end
login:register()
