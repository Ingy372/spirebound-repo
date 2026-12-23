-- Journal window (roadmap 6.1). Press J. Tabs ask the server (opcode 210, {t="journal", tab=...})
-- and show the text lines it sends back. Server side: lib/spirebound/journal.lua
SpireJournalUi = {}
local win = nil
local TABS = {
  { 'tonight', 'Tonight' }, { 'upgrade', 'Upgrade' }, { 'secrets', 'Secrets' }, { 'discoveries', 'Discoveries' }, { 'bestiary', 'Bestiary' }, { 'fishing', 'Fishing' }, { 'cooking', 'Cooking' }, { 'quests', 'Quests' },
  { 'task', 'Task' }, { 'chronicle', 'Chronicle' }, { 'top', 'Top' }, { 'memorial', 'Memorial' }, { 'howto', 'How do I' }, { 'commands', 'Commands' },
}
-- Roadmap R19: every chat command a player needs, one click away (the Commands tab sends it for you)
local COMMANDS = {
  { '!upgrade', 'My next upgrade: weapon, path and style' }, { '!style', 'My style tree and my next choice' },
  { '!hunt', 'Where should I hunt for my level?' }, { '!guide', 'Read the starter letter again' },
  { '!spells', 'Every spell of my path' }, { '!rules', 'The rules' },
  { '!taskshop', 'Spend task points' }, { '!top', 'Top climbers' }, { '!memorial', 'The fallen of the Death Game' }, { '!beacon', 'Floor Beacon fires' }, { '!camp', 'The Stair Camp: the server-wide effort before the Axe-Lord' }, { '!ledger', 'What the Arbiter has recorded about me' }, { '!petition', 'Tell the Arbiter: a bug, a wish, a complaint, or breach: ...' },
  { '!path', 'Season Path goals' }, { '!chronicle', 'My Spire Chronicle (this season)' }, { '!trophies', 'My boss trophies' }, { '!openhouse', 'Open my house to visitors' }, { '!manor', 'Spire Manor: what it offers (!manor recall at a gate)' }, { '!house', 'What this house can do; my paid house' }, { '!tour', 'Tour an unsold estate or the manor (at its door)' }, { '!rent', 'Rent a manor guest house that is to let (at its door)' },
  { '!portal', 'My house portals (travel, or !portal set <n>)' }, { '!private', 'Private boss hall (party leader, top of a labyrinth)' },
  { '!pvp', 'My PvP protection (from level 10: !pvp fight or !pvp safe)' }, { '!company', 'The Company Board: find a group, list yourself, or hire a companion' }, { '!dismiss', 'Send your hired companions away (their hire ends)' }, { '!lfg', 'Show or hide me as looking for a guild (Guildwarden Sela)' }, { '!language', 'Change language (en, pt, es)' },
  { '!arena join', 'Join the arena event' }, { '!siege join', 'Join the Spire Siege' },
  { '!buyhouse', 'Buy the house whose door I face' }, { '!report', 'Report a player (add: name, what happened)', true },
  { '!summon', 'Summoning Circle in my house (add: boss name)', true }, { '!dice', 'Bet in a Fortune Hall (add: amount high|low)', true },
  { '!fortune', 'Make my house a Fortune Hall (add: license)', true }, { '!mannequin', 'Show my outfit on a house mannequin' },
  { '!cooking', 'My Cooking skill and the cooking window' }, { '!pond', 'My house pond' }, { '!answer', 'Answer the Tower Quiz (add: your answer)', true }, { '!warroom', 'My guild war room' }, { '!journal', 'Open this Journal' },
  { '!dusk', 'My Dusk writ and Dusk Marks (from level 30)' }, { '!bestiary', 'My Floor 1 bestiary' },
  { '!finds', 'My Floor 1 Discoveries' }, { '!finds anonymous', 'Hide or show my name in find announcements' }, { '!aura', 'My auras (add: name or off)', true }, { '!title', 'My titles: choose the one others see (add: name or off)', true },
}
-- The first page: "How do I" for a climber below level 10, "Tonight" for everyone else (first-hours playtest,
-- 2026-12-23: a new player's first Journal was a wall of tonight's events). After that, the last tab opened.
local current = nil
local function firstTab()
  local player = g_game.getLocalPlayer()
  if player and player:getLevel() < 10 then
    return 'howto'
  end
  return 'tonight'
end
local LABELS = {
  pt = { tonight = 'Esta noite', bestiary = 'Bestiário', upgrade = 'Melhoria', secrets = 'Segredos', discoveries = 'Descobertas', fishing = 'Pesca', quests = 'Missões', task = 'Tarefa', chronicle = 'Crônica', top = 'Top', memorial = 'Memorial', howto = 'Como faço', commands = 'Comandos', close = 'Fechar', journal = 'Diário', loading = 'carregando...' },
  es = { tonight = 'Esta noche', bestiary = 'Bestiario', upgrade = 'Mejora', secrets = 'Secretos', discoveries = 'Descubrimientos', fishing = 'Pesca', quests = 'Misiones', task = 'Tarea', chronicle = 'Crónica', top = 'Top', memorial = 'Memorial', howto = 'Cómo hago', commands = 'Comandos', close = 'Cerrar', journal = 'Diario', loading = 'cargando...' },
}
SpireJournalUi.lang = 'en'
local function label(key, english)
  local l = LABELS[SpireJournalUi.lang]
  return (l and l[key]) or english
end

local function showCommands()
  if not win then
    return
  end
  win:setText(label('journal', 'Journal') .. ' - ' .. label('commands', 'Commands'))
  local body = win:getChildById('body')
  body:destroyChildren()
  for _, c in ipairs(COMMANDS) do
    local b = g_ui.createWidget('Button', body)
    b:setText(c[1] .. '   ' .. c[2])
    b:setHeight(20)
    b.onClick = function()
      if c[3] then -- the command needs more words: put it in the chat line to finish
        modules.game_console.setTextEditText(c[1] .. ' ')
      else
        g_game.talk(c[1])
      end
    end
  end
end

local function request(tab)
  current = tab
  if tab == 'commands' then
    showCommands()
    return
  end
  local protocol = g_game.getProtocolGame()
  if protocol then
    protocol:sendExtendedJSONOpcode(210, { t = 'journal', tab = tab })
  end
  if win then
    win:setText(label('journal', 'Journal') .. ' - ' .. label('loading', 'loading...'))
  end
end

function SpireJournalUi.show(data)
  if data.open and data.tab then -- the server asked to open the window on this tab (!upgrade)
    current = data.tab
    if not win then
      SpireJournalUi.toggle()
      return
    end
  end
  if not win or data.tab ~= current then
    return
  end
  win:setText(label('journal', 'Journal') .. ' - ' .. (data.title or ''))
  local body = win:getChildById('body')
  body:destroyChildren()
  for _, line in ipairs(data.lines or {}) do
    local l = g_ui.createWidget('Label', body)
    l:setTextWrap(true)
    l:setTextAutoResize(true)
    l:setFont('verdana-11px-rounded')
    l:setText(line)
    if line:sub(1, 3) == '[x]' then
      l:setColor('#9fe0a0')
    elseif line:sub(1, 3) ~= '[ ]' and not line:find('^%s') and #(data.lines) > 1 then
      l:setColor('#ffd27f')
    end
  end
end

function SpireJournalUi.hide()
  if win then
    win:destroy()
    win = nil
  end
end

function SpireJournalUi.toggle()
  if win then
    SpireJournalUi.hide()
    return
  end
  if not g_game.isOnline() then
    return
  end
  win = g_ui.loadUI('/modules/game_spirebound/journal', g_ui.getRootWidget())
  local tabs = win:getChildById('tabs')
  for _, t in ipairs(TABS) do
    local b = g_ui.createWidget('SpireTabButton', tabs)
    b:setText(label(t[1], t[2]))
    b.onClick = function() request(t[1]) end
  end
  win:getChildById('closeButton'):setText(label('close', 'Close'))
  win:show()
  win:raise()
  win:focus()
  request(current or firstTab())
end
