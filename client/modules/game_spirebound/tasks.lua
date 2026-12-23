-- Task window (Jay, 2026-11-13): every floor's taskmaster opens the same menu, listing that floor's monsters.
-- The server sends {t="tasks", master, floor, points, active, list={...}} when you greet a taskmaster;
-- the buttons send {t="task", a="take"|"report"|"cancel", id} back. Server side: lib/spirebound/tasks.lua
SpireTasksUi = {}
local label = SpireLabels.get -- the window's fixed words in the player's language (labels.lua)
local win = nil

local function send(action, id)
  local protocol = g_game.getProtocolGame()
  if protocol then
    protocol:sendExtendedJSONOpcode(210, { t = 'task', a = action, id = id })
  end
end

local function waitText(seconds)
  local h = math.floor(seconds / 3600)
  local m = math.floor((seconds % 3600) / 60)
  if h > 0 then
    return string.format(label('waitHours', 'in %dh %dm'), h, m)
  end
  return string.format(label('waitMinutes', 'in %dm'), math.max(1, m))
end

local function points(n)
  return string.format(n == 1 and label('onePoint', '%d point') or label('manyPoints', '%d points'), n)
end

local function taskPoints(n)
  return string.format(n == 1 and label('oneTaskPoint', '%d task point') or label('manyTaskPoints', '%d task points'), n)
end

function SpireTasksUi.hide()
  if win then
    win:destroy()
    win = nil
  end
end

function SpireTasksUi.show(data)
  if not g_game.isOnline() then
    return
  end
  if not win then
    win = g_ui.loadUI('/modules/game_spirebound/tasks', g_ui.getRootWidget())
    win:getChildById('activeBox'):getChildById('report'):setText(label('taskReport', 'Report'))
    win:getChildById('activeBox'):getChildById('cancel'):setText(label('taskCancel', 'Cancel task'))
    win:getChildById('hint'):setText(label('taskHint', 'One task at a time. Each task can be done once a day. Spend points with !taskshop.'))
    win:getChildById('closeButton'):setText(label('close', 'Close'))
    win:getChildById('activeBox'):getChildById('report').onClick = function() send('report') end
    win:getChildById('activeBox'):getChildById('cancel').onClick = function() send('cancel') end
  end
  win:setText(data.master and string.format(label('tasksMaster', '%s - Floor %d hunting tasks'), data.master, data.floor or 0)
    or label('tasksTitle', 'Hunting Tasks'))
  local d = type(data.daily) == 'table' and data.daily or nil
  local pts = string.format(label('taskPoints', 'Task points: %d        Pick a task:'), data.points or 0)
  if d then -- Jay, Q170: the day's first three hand-ins are daily tasks and pay most
    pts = string.format(label('taskDailyLeft', 'Daily tasks left: %d of %d (next: %d%% of its kills\' exp)'),
      d.left or 0, d.total or 0, d.nextShare or 0) .. '        ' .. pts
  end
  win:getChildById('points'):setText(pts)

  local box = win:getChildById('activeBox')
  local a = data.active
  local hasActive = type(a) == 'table'
  local bar = box:getChildById('activeBar')
  if hasActive then
    local done = (a.kills or 0) >= (a.count or 1)
    box:getChildById('activeText'):setText(string.format(label('taskCurrent', 'Current task: %s (Floor %d)  -  %d of %d  -  reward %d gold, %d exp, %s'),
      a.monster, a.floor or 0, a.kills or 0, a.count or 0, a.gold or 0, a.xp or 0, points(a.points or 0)))
    bar:setPercent(math.floor(100 * (a.kills or 0) / math.max(1, a.count or 1)))
    bar:setText(done and label('taskDone', 'Done! Press Report.') or string.format('%d / %d', a.kills or 0, a.count or 0))
    bar:setVisible(true)
    box:getChildById('report'):setEnabled(done)
    box:getChildById('cancel'):setEnabled(true)
  else
    box:getChildById('activeText'):setText(label('taskNone', 'No task yet. Pick one below.'))
    bar:setVisible(false)
    box:getChildById('report'):setEnabled(false)
    box:getChildById('cancel'):setEnabled(false)
  end

  local list = win:getChildById('list')
  list:destroyChildren()
  for _, row in ipairs(data.list or {}) do
    local w = g_ui.createWidget('SpireTaskRow', list)
    local look = row.look or {}
    if (look[1] or 0) > 0 then
      w:getChildById('look'):setOutfit({ type = look[1], head = look[2] or 0, body = look[3] or 0, legs = look[4] or 0, feet = look[5] or 0 })
    end
    w:getChildById('name'):setText(row.monster)
    local info = string.format(label('taskRow', 'Hunt %d   -   %d gold   -   %d exp   -   %s'), row.count, row.gold, row.xp or 0, taskPoints(row.points))
    if type(row.lo) == 'number' then -- the levels its hunting grounds suit (first-hours playtest, 2026-12-23)
      info = info .. string.format(label('taskLevels', '   -   levels %d-%d'), row.lo, row.hi or row.lo)
        .. (row.fit == 0 and label('taskYourLevel', ' (your level)') or '')
    end
    w:getChildById('info'):setText(info)
    local b = w:getChildById('take')
    if row.status == 'active' then
      b:setText(label('taskYours', 'Your task'))
      b:setEnabled(false)
      w:setBorderColor('#4a6a4a')
    elseif row.status == 'wait' then
      b:setText(waitText(row.wait or 0))
      b:setEnabled(false)
      b:setTooltip(label('taskWaitTip', 'You did this one recently. It comes back after 20 hours.'))
    else
      b:setText(label('taskTake', 'Take task'))
      b:setEnabled(not hasActive)
      if hasActive then
        b:setTooltip(label('taskBusyTip', 'Finish or cancel your current task first.'))
      end
      b.onClick = function() send('take', row.id) end
    end
  end
  win:show()
  win:raise()
  win:focus()
end
