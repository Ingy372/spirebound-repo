-- The Spire Shop window (roadmap SH2; design docs/superpowers/specs/2026-12-08-spire-shop-catalogue-design.md section 4).
-- Opened from the top bar. Categories down the left, items as pictures with their one honest line, and a preview of
-- your own character wearing the outfit or riding the mount, turning round. The server sends everything:
-- {t="shopwin", coins, cats, cat, items, me} (server: scripts/spirebound/shop_window.lua); buttons send
-- {t="shopwin", a="open"|"cat"|"tryon"|"buy", cat, id}. While the shop is off the server closes the window again.
SpireShopUi = { cat = nil, items = {}, me = nil }
local win, turnEvent, dir = nil, nil, 0
local label = SpireLabels.get -- the window's fixed words in the player's language (labels.lua)

local function send(a, extra)
  local protocol = g_game.getProtocolGame()
  if protocol then
    local msg = { t = 'shopwin', a = a }
    for k, v in pairs(extra or {}) do msg[k] = v end
    protocol:sendExtendedJSONOpcode(210, msg)
  end
end

local function myOutfit()
  local me = SpireShopUi.me or {}
  local p = g_game.getLocalPlayer()
  local o = p and p:getOutfit() or {}
  return { type = me.type or o.type or 128, head = me.head or o.head or 0, body = me.body or o.body or 0,
    legs = me.legs or o.legs or 0, feet = me.feet or o.feet or 0, addons = me.addons or o.addons or 0 }
end

-- the outfit a picture spec shows: an outfit look on you, you riding a mount, or plain you
local function outfitFor(pic)
  local o = myOutfit()
  if pic and pic.outfit then
    o.type, o.addons = pic.outfit, 3
  end
  if pic and pic.mount then
    o.mount = pic.mount
  end
  return o
end

local function stopTurning()
  if turnEvent then removeEvent(turnEvent) turnEvent = nil end
end

-- the preview turns round once a second (north, east, south, west) so every side is seen
local function turn()
  stopTurning()
  if not win then return end
  local look = win:recursiveGetChildById('previewLook')
  dir = (dir + 1) % 4
  if look then
    pcall(function()
      local c = look:getCreature()
      if c then c:setDirection(dir) end
    end)
  end
  turnEvent = scheduleEvent(turn, 1000)
end

function SpireShopUi.preview(row)
  if not win or not row then return end
  SpireShopUi.previewing = row.id
  local box = win:getChildById('previewBox')
  local look, item = box:getChildById('previewLook'), box:getChildById('previewItem')
  box:getChildById('previewTitle'):setText(row.name)
  local pic = row.pic or {}
  if pic.item then
    look:setVisible(false)
    item:setVisible(true)
    item:setItemId(pic.item)
  else
    item:setVisible(false)
    look:setVisible(true)
    look:setOutfit(outfitFor(pic))
    pcall(function() look:setAnimate(true) end)
    turn()
  end
  local note = row.label or ''
  if pic.self then
    note = note .. '\n' .. label('shopArtMaking', '(Its art is still being made: you see yourself as you are.)')
  elseif row.placeholder then
    note = note .. '\n' .. label('shopArtLater', '(A placeholder picture until its own art is made.)')
  end
  box:getChildById('previewNote'):setText(note)
end

function SpireShopUi.hide()
  stopTurning()
  if win then
    win:destroy()
    win = nil
  end
end

function SpireShopUi.toggle()
  if win then
    SpireShopUi.hide()
  else
    send('open', { cat = SpireShopUi.cat })
  end
end

local function priceText(row)
  if row.given then
    return label('shopGiven', 'Given, never sold')
  end
  return string.format(label('shopPrice', '%d coins'), row.price or 0)
end

function SpireShopUi.show(data)
  if not g_game.isOnline() then return end
  if not win then
    win = g_ui.loadUI('/modules/game_spirebound/shop', g_ui.getRootWidget())
    win:setText(label('shopTitle', 'The Spire Shop'))
    win:getChildById('closeButton'):setText(label('close', 'Close'))
    win:getChildById('previewBox'):getChildById('previewTitle'):setText(label('shopPick', 'Pick Preview on an item to see it on you.'))
  end
  SpireShopUi.cat, SpireShopUi.items, SpireShopUi.me = data.cat, data.items or {}, data.me
  win:getChildById('coins'):setText(string.format(label('shopCoins', 'Your %s: %d'), data.currency or 'Spire Coins', data.coins or 0))
  win:getChildById('note'):setText(data.note or '')

  local cats = win:getChildById('cats')
  cats:destroyChildren()
  for _, c in ipairs(data.cats or {}) do
    local b = g_ui.createWidget('SpireShopCat', cats)
    b:setId('cat_' .. c.id)
    b:setText(string.format('%s (%d)', c.name, c.n or 0))
    b:setOn(c.id == data.cat)
    if c.id == data.cat then b:setColor('#ffd27f') end
    b.onClick = function() send('cat', { cat = c.id }) end
  end

  local list = win:getChildById('list')
  list:destroyChildren()
  for _, row in ipairs(SpireShopUi.items) do
    local w = g_ui.createWidget('SpireShopRow', list)
    w:setId('row_' .. row.id)
    local pic = row.pic or {}
    if pic.item then
      w:getChildById('look'):setVisible(false)
      w:getChildById('item'):setItemId(pic.item)
    else
      w:getChildById('item'):setVisible(false)
      w:getChildById('look'):setOutfit(outfitFor(pic))
    end
    w:getChildById('name'):setText(row.name .. (row.owned and label('shopOwned', '  (yours)') or '')
      .. (row.placeholder and label('shopNoArt', '  [placeholder picture]') or ''))
    w:getChildById('label'):setText(row.label or '')
    w:getChildById('price'):setText(priceText(row))
    w:getChildById('preview'):setText(label('shopPreview', 'Preview'))
    if SpireLabels.translated() then -- "Ver" is short and "Comprar" is long: the row stays as wide
      w:getChildById('preview'):setWidth(46)
      w:getChildById('buy'):setWidth(60)
    end
    w:getChildById('preview').onClick = function() SpireShopUi.preview(row) end
    local t = w:getChildById('tryon')
    t:setText(label('shopTryOn', 'Try on'))
    if row.tryon == 'yes' then
      t.onClick = function() send('tryon', { id = row.id, cat = data.cat }) end
      t:setTooltip(label('shopTryTip', 'Wear it for five minutes in town, once a day.'))
    else
      t:setEnabled(false)
      t:setTooltip(row.tryon == 'used' and (row.tryonWhy or label('shopTriedTip', 'Tried on today.'))
        or label('shopNoTryTip', 'Only outfits and mounts can be tried on.'))
    end
    local b = w:getChildById('buy')
    b:setText(label('shopBuy', 'Buy'))
    b:setEnabled(row.buy == true)
    if row.buy then
      b.onClick = function() send('buy', { id = row.id, cat = data.cat }) end
    else
      b:setTooltip(row.why or '')
    end
  end
  if SpireShopUi.previewing then
    for _, row in ipairs(SpireShopUi.items) do
      if row.id == SpireShopUi.previewing then SpireShopUi.preview(row) end
    end
  end
  win:show()
  win:raise()
  win:focus()
end

function SpireShopUi.said(data)
  if win then
    local l = win:getChildById('said')
    l:setText(data.text or '')
    l:setColor(data.ok and '#9fe0a0' or '#ff9a9a')
  end
end

-- for the autopilot (client/modules/game_autopilot): press a button of the window as a player does
function SpireShopUi.press(what, id)
  if not win then return false end
  if what == 'cat' then
    local b = win:recursiveGetChildById('cat_' .. id)
    if b and b.onClick then b.onClick(b) return true end
    return false
  end
  local row = win:recursiveGetChildById('row_' .. (id or ''))
  local b = row and row:getChildById(what)
  if b and b:isEnabled() and b.onClick then b.onClick(b) return true end
  return false
end

function SpireShopUi.window()
  return win
end
