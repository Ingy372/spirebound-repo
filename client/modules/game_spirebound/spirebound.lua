-- Spirebound client UI (roadmap 1.20). Talks to the server over extended opcode 210 (JSON);
-- server side: server/data-spirebound/lib/spirebound/client_link.lua
local OPCODE = 210
local label = SpireLabels.get -- our fixed words in the player's language (labels.lua)
local floorLabel, diffLabel, taskLabel = nil, nil, nil
local floorText, zoneText, beaconText = '', '', '' -- beaconText: Floor Beacons (roadmap M1)
local pvpLockText = '' -- M5: shown while helpers only heal
local pvpLockOn = false
local arbiterText = '' -- the Arbiter (v2 design 5.3/5.4): the Spire's mood word and the favour on this ground
local ZONES = {
  town = { 'zoneTown', 'Safe zone' }, guarded = { 'zoneGuarded', 'Guarded' }, open = { 'zoneOpen', 'Open PvP' },
  contested = { 'zoneContested', 'Contested' }, deadzone = { 'zoneDead', 'DEADZONE' }, bossroom = { 'zoneBoss', 'Boss room: PvP on' },
}

local function updateFloorLabel()
  if floorLabel then
    floorLabel:setText(floorText .. (zoneText ~= '' and ('   [' .. zoneText .. ']') or '') .. beaconText .. arbiterText .. pvpLockText)
  end
end
local cursorEvent = nil
local IMG = '/modules/game_spirebound/images/'

-- SAO-style cursors mapped onto Tibia skulls (DESIGN.md 6.1)
local function cursorFor(creature, skull)
  if not creature:isPlayer() then
    return nil
  end
  if skull == SkullRed then
    return IMG .. 'cursor_red'
  elseif skull == SkullBlack then
    return IMG .. 'cursor_black'
  elseif skull == SkullWhite or skull == SkullYellow or skull == SkullOrange then
    return IMG .. 'cursor_orange'
  end
  return IMG .. 'cursor_green'
end

local originalOnSkullChange = nil

local function refreshCursors()
  local player = g_game.getLocalPlayer()
  if player then
    for _, c in ipairs(g_map.getSpectators(player:getPosition(), false)) do
      if c:isPlayer() then
        local path = cursorFor(c, c:getSkull())
        if path then
          c:setSkullTexture(path)
        end
      end
    end
  end
  cursorEvent = scheduleEvent(refreshCursors, 1000)
end

-- G1: put the path's first spells on action bar 1, buttons 3 and 4 (the stock client fills them with Tibia spell words);
-- button 5 (a third Tibia spell) is cleared. Buttons 1-2 keep the stock potions.
-- Grok session 3: the stock client keeps one bar per class, pre-filled with Tibia spells; when the class changed,
-- that bar came back and hid ours. Now the server sends the list at every login and right after the Registrar, and
-- here a button is only replaced when it is empty or still holds one of the stock Tibia spells: whatever a player
-- put there themselves stays.
local STOCK_WORDS = { ['exura infir'] = true, ['exori infir tera'] = true, ['exevo infir frigo hur'] = true }

local function buttonText(ab, slot, bar)
  local ok, m = pcall(ab.ApiJson.getMapping, bar or 1, slot)
  if not ok or not m then return nil, true end
  local s = m.actionsetting or m
  return s.chatText, (s.chatText == nil and s.useObject == nil and s.passiveId == nil and s.action == nil)
end

local function replaceable(ab, slot, ours)
  local text, empty = buttonText(ab, slot)
  return empty or (text and (STOCK_WORDS[text:lower()] or ours[text:lower()]))
end

local function seedSpellBar(list)
  local ab = modules.game_actionbar
  if not ab or not ab.ApiJson or not ab.actionBars or type(list) ~= 'table' then
    return
  end
  local ours = {}
  for _, words in ipairs(list) do ours[words:lower()] = true end
  local slots = { 3, 4 }
  for i, words in ipairs(list) do
    if slots[i] and replaceable(ab, slots[i], ours) then
      ab.ApiJson.createOrUpdateText(1, slots[i], words, true)
    end
  end
  local text5 = buttonText(ab, 5)
  if ab.ApiJson.removeAction and text5 and STOCK_WORDS[text5:lower()] then
    ab.ApiJson.removeAction(1, 5)
  end
  local bar = ab.actionBars[1]
  if bar and bar.tabBar and ab.updateButton then
    for _, n in ipairs({ 3, 4, 5 }) do
      local b = bar.tabBar:getChildById('1.' .. n)
      if b then
        pcall(ab.updateButton, b)
      end
    end
  end
  if ab.ApiJson.saveData then
    pcall(ab.ApiJson.saveData)
  end
end

-- SP2, the unlock moment: a spell just learned goes on the first free button of the first bar (or takes the place
-- of the spell it replaces), unless it is on the bar already
local function addSpellToBar(words, replaces)
  local ab = modules.game_actionbar
  if not ab or not ab.ApiJson or not ab.actionBars or type(words) ~= 'string' then
    return
  end
  -- the first bar's first twelve buttons, then the second bar's (seen in a client 2026-12-22: with the first twelve
  -- taken, a new spell went nowhere)
  local free, old
  for _, barId in ipairs({ 1, 2 }) do
    for slot = 1, 12 do
      local text, empty = buttonText(ab, slot, barId)
      if text and text:lower() == words:lower() then
        return
      end
      if type(replaces) == 'string' and text and text:lower() == replaces:lower() then
        old = old or { barId, slot }
      end
      if empty and not free then
        free = { barId, slot }
      end
    end
  end
  local at = old or free
  if not at or not pcall(ab.ApiJson.createOrUpdateText, at[1], at[2], words, true) then
    return
  end
  local barId, slot = at[1], at[2]
  local bar = ab.actionBars[barId]
  if bar and bar.tabBar and ab.updateButton then
    local b = bar.tabBar:getChildById(barId .. '.' .. slot)
    if b then
      pcall(ab.updateButton, b)
    end
  end
  if ab.ApiJson.saveData then
    pcall(ab.ApiJson.saveData)
  end
end

-- The last message of each kind that writes our own words on the screen: they are read again when the language changes
local WORDED = { floor = true, arbiter = true, pvplock = true, beacon = true, zone = true, difficulty = true, taskcount = true }
local last = {}

local function buttonTips()
  if SpireJournalUi.button then
    SpireJournalUi.button:setTooltip(label('journalTip', 'Journal (J): quests, secrets, commands'))
  end
  if SpireShopUi.button then
    SpireShopUi.button:setTooltip(label('shopTip', 'The Spire Shop: looks, homes and comforts'))
  end
end

local function onMessage(protocol, opcode, data)
  if type(data) ~= 'table' then
    return
  end
  if WORDED[data.t] then
    last[data.t] = data
  end
  if data.t == 'floor' then
    floorText = (data.n and data.n > 0) and string.format(label('floor', 'Floor %d - %s'), data.n, data.name or '') or ''
    updateFloorLabel()
  elseif data.t == 'arbiter' then
    -- the Spire's mood (Calm, Stirring, Restless, Wrathful) and the Arbiter's favour on the ground you stand in
    arbiterText = '   ' .. string.format(label('spireMood', 'The Spire: %s'), data.mood or '')
      .. ((data.favour and data.favour > 0) and '   ' .. string.format(label('favour', "Arbiter's favour +%d%%"), data.favour) or '')
    updateFloorLabel()
  elseif data.t == 'pvplock' then
    -- M5 (DESIGN.md 12): in a fight with a player the built-in helpers only heal (client/modules/game_spirebound/bot/spirebound_pvp_guard.lua)
    pvpLockOn = data.on == true
    pvpLockText = pvpLockOn and '   [' .. label('pvpLock', 'Player fight: helpers heal only') .. ']' or ''
    updateFloorLabel()
  elseif data.t == 'beacon' then
    -- Floor Beacons: how many of the town's fire bowls burn on this floor (each +5% experience and loot)
    if data.n and data.n > 0 and data.lit and data.lit > 0 then
      beaconText = '   ' .. string.format(label('beacon', 'Beacon %d/%d (+%d%%, %d min)'), data.lit, data.slots or 4, data.lit * 5, data.mins or 0)
    else
      beaconText = ''
    end
    updateFloorLabel()
  elseif data.t == 'zone' then
    local z = ZONES[data.tier]
    zoneText = z and label(z[1], z[2]) or ''
    updateFloorLabel()
  elseif data.t == 'difficulty' then
    if diffLabel then
      local text = ''
      if data.mode == 2 then
        text = label('hardcore', 'Hardcore')
        diffLabel:setColor('#ff9a3c')
      elseif data.mode == 3 then
        text = label('deathGame', 'Death Game')
        diffLabel:setColor('#ff4040')
      end
      diffLabel:setText(text)
    end
  elseif data.t == 'taskcount' then
    -- the hunting task's kills, always in sight (Jay, 2026-12-28)
    if taskLabel then
      local n, count = data.n or 0, data.count or 0
      if count <= 0 then
        taskLabel:setText('')
      elseif n >= count then
        taskLabel:setColor('#7dff7d')
        taskLabel:setText(string.format(label('taskCountDone', '%s task: %d of %d. Done! Report to a taskmaster.'), data.name or '', n, count))
      else
        taskLabel:setColor('#ffd97a')
        taskLabel:setText(string.format(label('taskCount', '%s task: %d of %d'), data.name or '', n, count))
      end
    end
  elseif data.t == 'spellbar' then
    seedSpellBar(data.list)
    -- again a moment later: a class change switches the client to that class's bar just after this message
    scheduleEvent(function() seedSpellBar(data.list) end, 1500)
  elseif data.t == 'newspell' then
    addSpellToBar(data.words, data.replaces)
  elseif data.t == 'spellranks' then
    if modules.game_spelllist and modules.game_spelllist.onSpellRanks then
      modules.game_spelllist.onSpellRanks(data)
    end
  elseif data.t == 'lang' then
    SpireJournalUi.lang = data.lang or 'en'
    if type(data.off) == 'table' then -- (commands switched off this season: the Commands tab leaves them out)
      SpireJournalUi.show({ off = data.off })
    end
    buttonTips()
    for _, message in pairs(last) do
      onMessage(protocol, opcode, message)
    end
  elseif data.t == 'journal' then
    SpireJournalUi.show(data)
  elseif data.t == 'tasks' then
    SpireTasksUi.show(data)
  elseif data.t == 'tasksclose' then
    SpireTasksUi.hide()
  elseif data.t == 'shopwin' then
    SpireShopUi.show(data)
  elseif data.t == 'shopwinclose' then
    SpireShopUi.hide()
  elseif data.t == 'shopwinsaid' then
    SpireShopUi.said(data)
  end
end

local function createUi()
  local mapPanel = modules.game_interface.getMapPanel()
  floorLabel = g_ui.createWidget('Label', mapPanel)
  floorLabel:setId('spireFloor')
  floorLabel:setFont('verdana-11px-rounded')
  floorLabel:setColor('#7fffd4')
  floorLabel:setTextAutoResize(true)
  floorLabel:addAnchor(AnchorTop, 'parent', AnchorTop)
  floorLabel:addAnchor(AnchorHorizontalCenter, 'parent', AnchorHorizontalCenter)
  floorLabel:setMarginTop(6)
  floorLabel:setPhantom(true)

  diffLabel = g_ui.createWidget('Label', mapPanel)
  diffLabel:setId('spireDifficulty')
  diffLabel:setTextAutoResize(true)
  diffLabel:addAnchor(AnchorTop, 'spireFloor', AnchorBottom)
  diffLabel:addAnchor(AnchorHorizontalCenter, 'parent', AnchorHorizontalCenter)
  diffLabel:setMarginTop(2)
  diffLabel:setPhantom(true)

  taskLabel = g_ui.createWidget('Label', mapPanel)
  taskLabel:setId('spireTask')
  taskLabel:setFont('verdana-11px-rounded')
  taskLabel:setTextAutoResize(true)
  taskLabel:addAnchor(AnchorTop, 'spireDifficulty', AnchorBottom)
  taskLabel:addAnchor(AnchorHorizontalCenter, 'parent', AnchorHorizontalCenter)
  taskLabel:setMarginTop(2)
  taskLabel:setPhantom(true)

end

local function destroyUi()
  if floorLabel then floorLabel:destroy() floorLabel = nil end
  if diffLabel then diffLabel:destroy() diffLabel = nil end
  if taskLabel then taskLabel:destroy() taskLabel = nil end
end

-- G5 (Grok playtest, 2026-11-24): the stock Store button opens an empty shop (ours comes with the website, Phase 7)
local function hideStore()
  local mp = modules.game_mainpanel
  local ui = mp and mp.optionsController and mp.optionsController.ui
  local store = ui and ui.onPanel and ui.onPanel.store
  if store and store:getChildCount() > 0 then
    store:destroyChildren()
    if mp.reloadMainPanelSizes then
      pcall(mp.reloadMainPanelSizes)
    end
  end
end

-- Tell the server which client build this is (Grok session 3 played on a weeks-old copy and reported long-fixed bugs).
-- Raise it together with SpireClient.CLIENT_VERSION (server lib/spirebound/client_link.lua) whenever a client module
-- changes in a way players must have.
local CLIENT_VERSION = 5

-- Party playtest 2026-11-26 (P2-14): the Skills panel's "XP Gain Rate" showed 7290% from level 1 (our 10x stage rate
-- plus the engine's low-level bonus, added up). It told players nothing useful, so the row is hidden.
local function hideXpRate()
  local w = modules.game_skills and modules.game_skills.skillsWindow
  local row = w and w:recursiveGetChildById('xpGainRate')
  if row and row:isVisible() then row:setVisible(false) end
end

local function onGameStart()
  SpireTibiaPages.onGameStart() -- (FB19: the client's empty Tibia pages stay closed)
  scheduleEvent(hideXpRate, 1500)
  scheduleEvent(hideXpRate, 6000)
  scheduleEvent(function()
    local protocol = g_game.getProtocolGame()
    if protocol then protocol:sendExtendedJSONOpcode(OPCODE, { t = 'hello', v = CLIENT_VERSION }) end
  end, 2000)
  destroyUi()
  createUi()
  removeEvent(cursorEvent)
  scheduleEvent(hideStore, 1500)
  -- Q51 (Grok playtest): the bot panel looked unfinished to a new player. Fold it once per install; the player can
  -- open it again, and from then on the bot keeps its own open/closed setting.
  scheduleEvent(function()
    local w = modules.game_bot and modules.game_bot.botWindow
    if not g_settings.getBoolean('spireBotFolded') and w and w.minimize then
      w:minimize()
      g_settings.set('spireBotFolded', true)
      g_settings.save()
    end
  end, 2500)
  -- J6: a new player needs the Battle List (clicking a name there is the easiest way to attack). Open it once per
  -- install; after that the player's own open/closed choice stands.
  scheduleEvent(function()
    if g_settings.getBoolean('spireBattleOpened') then return end
    local b = modules.game_battle
    local button = rootWidget:recursiveGetChildById('battleButton') -- the Battle List's toggle: "on" while it is open
    if b and b.toggle and button and not button:isOn() then pcall(b.toggle) end
    g_settings.set('spireBattleOpened', true)
    g_settings.save()
  end, 2600)
  -- (polling every creature with g_map.getSpectators crashed the Windows client (heap corruption); cursors now update only when the server sends a skull change)
end

local function onGameEnd()
  last = {}
  pvpLockOn, pvpLockText = false, '' -- a new login starts without a player fight
  SpireJournalUi.hide()
  SpireTasksUi.hide()
  SpireShopUi.hide()
  removeEvent(cursorEvent)
  destroyUi()
end

-- The built-in bot's Spirebound scripts (M5 and the cavebot report). vBot copies its default config into the player's
-- own folder only the first time, so a player who installed earlier would never get a new script. Every client start
-- refreshes them in each vBot config the player has, and adds them to that config's load order once.
local BOT_SCRIPTS = { 'spirebound_report', 'spirebound_mark', 'spirebound_pvp_guard' }
-- B1 (2026-11-25): this client build hangs for good when a label that wraps its text sits in a hidden bot tab or
-- panel (it has no width, so the wrapping never ends). Switching the bot on froze the client every time. Fix:
-- spirebound_fixes.otui (vBot imports every layout in its vBot folder at start, after its own) redefines vBot's
-- wrapping labels without wrapping, and the cavebot editor's one wrapping label gets a fixed height. Rule for any
-- bot layout we add: no text-wrap on labels in bot tabs.
local EDITOR_OLD = "    text: Double click on action from action list to edit it\n    text-align: center\n    text-auto-resize: true\n    text-wrap: true\n"
local EDITOR_NEW = "    text: Double-click an action to edit it\n    text-align: center\n    height: 14\n"
local function patchEditor(cfg)
  local f = '/bot/' .. cfg .. '/cavebot/editor.otui'
  if not g_resources.fileExists(f) then return end
  local t = g_resources.readFileContents(f):gsub('\r', '')
  local s, e = t:find(EDITOR_OLD, 1, true)
  if s then
    g_resources.writeFileContents(f, t:sub(1, s - 1) .. EDITOR_NEW .. t:sub(e + 1))
  end
end
local function syncBotScripts()
  for _, cfg in ipairs(g_resources.listDirectoryFiles('/bot', false, false) or {}) do
    local loader = '/bot/' .. cfg .. '/_Loader.lua'
    if g_resources.fileExists(loader) and g_resources.directoryExists('/bot/' .. cfg .. '/vBot') then
      for _, name in ipairs(BOT_SCRIPTS) do
        local src = g_resources.readFileContents('/modules/game_spirebound/bot/' .. name .. '.lua')
        local dst = '/bot/' .. cfg .. '/vBot/' .. name .. '.lua'
        if src and src:len() > 0 and (not g_resources.fileExists(dst) or g_resources.readFileContents(dst) ~= src) then
          g_resources.writeFileContents(dst, src)
        end
      end
      local fixes = g_resources.readFileContents('/modules/game_spirebound/bot/spirebound_fixes.otui')
      local fixDst = '/bot/' .. cfg .. '/vBot/spirebound_fixes.otui'
      if fixes and fixes:len() > 0 and (not g_resources.fileExists(fixDst) or g_resources.readFileContents(fixDst) ~= fixes) then
        g_resources.writeFileContents(fixDst, fixes)
      end
      patchEditor(cfg)
      local lt = g_resources.readFileContents(loader)
      -- Q16 / roadmap R15: no automatic attack or spell rotation, no combo helper, no script editor, no pushmax.
      -- The installer removes them from fresh installs; older installs still had them in their own copy.
      if lt then
        local before = lt
        for _, m in ipairs({ '"AttackBot", %-%- last of major modules', '"combo",', '"ingame_editor",', '"pushmax",' }) do
          lt = lt:gsub('\n  ' .. m .. '\r?', '')
        end
        if lt ~= before then
          g_resources.writeFileContents(loader, lt)
        end
      end
      if lt and not lt:find('"spirebound_pvp_guard"', 1, true) then
        if not lt:find('"spirebound_report"', 1, true) then
          lt = lt:gsub('  "cavebot_control_panel"', '  "cavebot_control_panel",\n  "spirebound_report"', 1)
        end
        lt = lt:gsub('  "HealBot",', '  "spirebound_mark",\n  "HealBot",', 1)
        lt = lt:gsub('  "new_healer",', '  "new_healer",\n  "spirebound_mark",', 1)
        lt = lt:gsub('  "eat_food",', '  "spirebound_mark",\n  "eat_food",\n  "spirebound_mark",', 1)
        lt = lt:gsub('  "spirebound_report"', '  "spirebound_mark",\n  "spirebound_report",\n  "spirebound_pvp_guard"', 1)
        g_resources.writeFileContents(loader, lt)
      end
    end
  end
end

-- C3 (Claude's playtest 2026-11-25): speech bubbles stayed on screen after a teleport (Registrar Maelis's lines
-- floated in the Proving). A jump to another floor or far away clears them, as Esc does.
-- NF8 (live check 2026-12-07): the Company Board's windows stayed on screen after the player walked away from the
-- board. They are server windows the client keeps until answered, so the client closes them itself once the player
-- is more than 2 tiles from where the window opened (or changes floor).
-- Known by their window numbers (server: company.lua 7601 to 7603, companions.lua 7611), not their titles: the titles
-- reach the client in the player's language.
local BOARD_WINDOWS = { [7601] = true, [7602] = true, [7603] = true, [7611] = true }
local boardWindowAt = nil
local function onModalDialog(id, title)
  local p = g_game.getLocalPlayer()
  boardWindowAt = (BOARD_WINDOWS[id] and p) and p:getPosition() or nil
end
local function closeBoardWindow()
  boardWindowAt = nil
  local m = modules.game_modaldialog
  local c = m and m.controllerModal
  if c and c.ui then
    c:unloadHtml()
  end
end

local function onPositionChange(player, newPos, oldPos)
  if oldPos and newPos and (newPos.z ~= oldPos.z or math.max(math.abs(newPos.x - oldPos.x), math.abs(newPos.y - oldPos.y)) > 8) then
    g_map.cleanTexts()
  end
  local at = boardWindowAt
  if at and newPos and (newPos.z ~= at.z or math.max(math.abs(newPos.x - at.x), math.abs(newPos.y - at.y)) > 2) then
    closeBoardWindow()
  end
end

-- Coins are used on the spot (Jay, 2026-12-09: "stacks of gold should turn into platinum upon right clicking.
-- not turning into crosshairs to use on yourself"). The client's item file marks coins as "use with", which
-- turns the pointer into crosshairs, so coins are never "use with" here. The server's own item file marks them
-- the same way and refuses a plain use ("You cannot use this object."), so a coin's use is sent as the coin used
-- with itself, which the server's change script accepts (night proofs gold_change and gold_selfuse, 2026-12-09).
local COINS = { [3031] = true, [3035] = true, [3043] = true }
local originalIsMultiUse
local originalUse, originalQuickLoot

function init()
  originalIsMultiUse = Item.isMultiUse
  Item.isMultiUse = function(self)
    if COINS[self:getId()] then return false end
    return originalIsMultiUse(self)
  end
  originalUse = g_game.use
  g_game.use = function(thing, ...)
    if thing and thing.isItem and thing:isItem() and COINS[thing:getId()] then
      return g_game.useWith(thing, thing)
    end
    return originalUse(thing, ...)
  end
  -- Jay, 2026-12-21 and 2026-12-28 (Toad Pond's chest: "still doesnt give me anything when i use it"): a left click on a
  -- chest standing in the world sends "loot this body", which the server refuses ("Sorry, not possible"). Only a body is
  -- looted that way; every other container is used.
  originalQuickLoot = g_game.sendQuickLoot
  g_game.sendQuickLoot = function(variant, thing, ...)
    if variant == 1 and thing and thing.isItem and thing:isItem() and not thing:isLyingCorpse() then
      return g_game.use(thing)
    end
    return originalQuickLoot(variant, thing, ...)
  end
  pcall(syncBotScripts)
  connect(LocalPlayer, { onPositionChange = onPositionChange, onExperienceRateChange = hideXpRate })
  ProtocolGame.registerExtendedJSONOpcode(OPCODE, onMessage)
  originalOnSkullChange = Creature.onSkullChange
  Creature.onSkullChange = function(self, skullId)
    local path = cursorFor(self, skullId)
    if path then
      self:setSkullTexture(path)
    elseif originalOnSkullChange then
      originalOnSkullChange(self, skullId)
    end
  end
  -- (G10b, seen in a client 2026-12-23: with chat on, a j typed in a line opened the Journal; the key works with chat off only)
  g_keyboard.bindKeyDown('J', function()
    if modules.game_console and modules.game_console.isChatEnabled and modules.game_console.isChatEnabled() then
      return
    end
    SpireJournalUi.toggle()
  end)
  -- R19: a top-bar button opens the Journal too (its Commands tab sends every chat command with a click)
  pcall(function()
    SpireJournalUi.button = modules.client_topmenu.addRightGameToggleButton('spireJournal', label('journalTip', 'Journal (J): quests, secrets, commands'),
      '/images/topbuttons/questlog', SpireJournalUi.toggle)
  end)
  -- SH2: the Spire Shop window (the server keeps it shut until launch)
  pcall(function()
    SpireShopUi.button = modules.client_topmenu.addRightGameToggleButton('spireShop', label('shopTip', 'The Spire Shop: looks, homes and comforts'),
      '/images/topbuttons/shop', SpireShopUi.toggle)
  end)
  connect(g_game, { onGameStart = onGameStart, onGameEnd = onGameEnd, onModalDialog = onModalDialog })
  if g_game.isOnline() then
    onGameStart()
  end
end

-- asked by the bot guard (client/modules/game_spirebound/bot/spirebound_pvp_guard.lua): is a player fight on?
function pvpLocked()
  return pvpLockOn
end

function hideJournal()
  SpireJournalUi.hide()
end

function hideTasks()
  SpireTasksUi.hide()
end

function hideShop()
  SpireShopUi.hide()
end

function terminate()
  if originalIsMultiUse then Item.isMultiUse = originalIsMultiUse end
  if originalUse then g_game.use = originalUse originalUse = nil end
  if originalQuickLoot then g_game.sendQuickLoot = originalQuickLoot originalQuickLoot = nil end
  g_keyboard.unbindKeyDown('J')
  if SpireJournalUi.button then
    SpireJournalUi.button:destroy()
    SpireJournalUi.button = nil
  end
  if SpireShopUi.button then
    SpireShopUi.button:destroy()
    SpireShopUi.button = nil
  end
  ProtocolGame.unregisterExtendedJSONOpcode(OPCODE)
  if originalOnSkullChange then
    Creature.onSkullChange = originalOnSkullChange
  end
  disconnect(LocalPlayer, { onPositionChange = onPositionChange, onExperienceRateChange = hideXpRate })
  disconnect(g_game, { onGameStart = onGameStart, onGameEnd = onGameEnd, onModalDialog = onModalDialog })
  onGameEnd()
end
