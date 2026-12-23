-- Roadmap FB19 (2026-12-23): the client's own Bestiary, Bosstiary and Boss Slots pages and its Boss Cooldowns window
-- read Tibia's creature list, which our monsters are not in. Seen in a client they are empty, and Boss Slots names
-- one of Tibia's bosses as the boosted boss. They are closed here: their buttons are hidden and asking for one of
-- the pages does nothing. Our own bestiary is the Journal's Bestiary tab.
SpireTibiaPages = {}

local PAGES = { bestiary = true, bosstiary = true, bossSlot = true }
local TOP_BUTTONS = { 'bossSlot', 'bosstiary', 'trackerButton', 'bosstiarytrackerButton' }

local function hide(widget)
  if widget then
    widget:setVisible(false)
    widget:setEnabled(false)
  end
end

local function closeCyclopedia()
  local cyc = modules.game_cyclopedia
  if not cyc then
    return
  end
  if not cyc.spirePagesClosed and cyc.SelectWindow and cyc.show and cyc.toggle then
    cyc.spirePagesClosed = true
    local select, show, toggle = cyc.SelectWindow, cyc.show, cyc.toggle
    cyc.SelectWindow = function(kind, back)
      if PAGES[kind] then
        kind = 'items'
      end
      return select(kind, back)
    end
    cyc.show = function(kind)
      if not PAGES[kind] then
        return show(kind)
      end
    end
    cyc.toggle = function(kind)
      if not PAGES[kind] then
        return toggle(kind)
      end
    end
    for _, name in ipairs({ 'toggleBestiaryTracker', 'toggleBosstiaryTracker' }) do
      if cyc.Cyclopedia and cyc.Cyclopedia[name] then
        cyc.Cyclopedia[name] = function() end
      end
    end
  end
  local ui = cyc.controllerCyclopedia and cyc.controllerCyclopedia.ui
  local tabs = ui and ui:recursiveGetChildById('buttonSelection')
  for kind in pairs(PAGES) do
    hide(tabs and tabs:recursiveGetChildById(kind))
  end
  for _, name in ipairs({ 'trackerMiniWindow', 'trackerMiniWindowBosstiary' }) do
    local w = cyc[name]
    if w and w:isVisible() then
      pcall(function() w:close() end)
    end
  end
end

local function closeBossCooldowns()
  local an = modules.game_analyser
  if not an or not an.toggleAnalysers then
    return
  end
  local w = an.openedWindows and an.openedWindows.bossButton
  if w and w:getParent() and w:isVisible() then
    pcall(function() an.toggleAnalysers('bossButton') end)
  end
  if not an.spireBossClosed then
    an.spireBossClosed = true
    local toggle = an.toggleAnalysers
    an.toggleAnalysers = function(id)
      if id ~= 'bossButton' then
        return toggle(id)
      end
    end
  end
  hide(an.analyserMiniWindow and an.analyserMiniWindow:recursiveGetChildById('bossButton'))
end

function SpireTibiaPages.apply()
  pcall(closeCyclopedia)
  pcall(closeBossCooldowns)
  local panel = modules.game_mainpanel
  for _, id in ipairs(TOP_BUTTONS) do
    pcall(function() hide(panel and panel.getButton and panel.getButton(id)) end)
  end
end

-- (the stock modules build their buttons when the game starts, some a moment later: closed three times over)
function SpireTibiaPages.onGameStart()
  for _, ms in ipairs({ 300, 2000, 6000 }) do
    scheduleEvent(SpireTibiaPages.apply, ms)
  end
end
