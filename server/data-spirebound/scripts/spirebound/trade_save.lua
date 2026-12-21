-- CR5 part 3 (2026-12-21): a finished trade is saved for both players at once.
-- The engine moves a trade's items in memory and writes each character to the database only at its next save (logout,
-- the server save, a regular save). If the taker logged out (saved, with the items) while the giver stayed online and the
-- server then crashed before the giver's next save, the giver came back with the items too: a copy. Tested with two real
-- characters (tools/loadtest.py review --only CR5): right after a trade the database still showed the old owner.
-- Now every accept saves both players a moment later (after the engine has moved the items), so the database always
-- holds both sides of a trade together. A player is saved at most once every SAVE_GAP seconds by this, so a trade window
-- opened and accepted over and over can't be used to slow the server down.
SpireTradeSave = SpireTradeSave or { last = {}, pending = {} }
SpireTradeSave.SAVE_GAP = 2
SpireTradeSave.DELAY_MS = 150

-- Pure: how many ms to wait before saving a player last saved at `last` (os.time), now `now`: at least DELAY_MS, and
-- never sooner than SAVE_GAP seconds after the last save (a later save still comes, so the final state is always kept)
function SpireTradeSave.wait(last, now)
	local gap = last and (last + SpireTradeSave.SAVE_GAP - now) * 1000 or 0
	return math.max(SpireTradeSave.DELAY_MS, gap)
end

local function saveOne(id)
	SpireTradeSave.pending[id] = nil
	local p = Player(id)
	if p then
		SpireTradeSave.last[id] = os.time()
		p:save()
	end
end

function SpireTradeSave.saveSoon(...)
	for _, p in ipairs({ ... }) do
		local id = p and p.getId and p:getId()
		if id and not SpireTradeSave.pending[id] then
			SpireTradeSave.pending[id] = true
			addEvent(saveOne, SpireTradeSave.wait(SpireTradeSave.last[id], os.time()), id)
		end
	end
end

local accept = EventCallback("SpireTradeSave")
function accept.playerOnTradeAccept(player, target, item, targetItem)
	SpireTradeSave.saveSoon(player, target)
	return true
end
accept:register()

-- The same for the mailbox: a parcel to someone offline is written into their record at once, while the sender kept it
-- until their own next save (a crash in between gave the parcel to both). The sender is saved a moment after mailing.
function SpireTradeSave.isMailbox(itemId)
	local it = ItemType(itemId)
	return it ~= nil and it:getId() ~= 0 and it:getName() == "mailbox"
end

function SpireTradeSave.mailboxAt(pos)
	if not pos or pos.x == CONTAINER_POSITION then
		return false
	end
	local tile = Tile(pos)
	for _, it in ipairs(tile and tile:getItems() or {}) do
		if SpireTradeSave.isMailbox(it:getId()) then
			return true
		end
	end
	return false
end

local mailed = EventCallback("SpireMailSave")
function mailed.playerOnItemMoved(player, item, count, fromPosition, toPosition, fromCylinder, toCylinder)
	if SpireTradeSave.mailboxAt(toPosition) then
		SpireTradeSave.saveSoon(player)
	end
end
mailed:register()
