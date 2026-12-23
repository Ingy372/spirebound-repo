-- The effect filmer's helper (art/workbench/fxcap.py, 2026-12-23: Jay wants a GIF of every custom spell effect as it
-- plays in the game). The filming itself is done from outside the client; this only sizes the window so the map is
-- drawn at exactly twice game size, and writes down where the character's own tile is drawn in the window.
-- Does nothing unless the client was started with SPIRE_FXCAP=1 in its environment and art/workbench/fxcap.py has put
-- a run file at modules/game_fxcap/run.json (never committed).
Fxcap = {}

local RUN = '/game_fxcap/run.json'
local VIEW = '/fxcap_view.json'
local event, lastSize

local function tileSpan(map, mine, cx, cy, r, alongX)
    -- the first and last window pixel, along one line through the map, that the character's own tile covers
    local a, b
    local from, to = alongX and r.x or r.y, alongX and (r.x + r.width - 1) or (r.y + r.height - 1)
    for v = from, to do
        local p = map:getPosition(alongX and { x = v, y = cy } or { x = cx, y = v })
        if p and p.x == mine.x and p.y == mine.y then
            a = a or v
            b = v
        end
    end
    return a, b
end

local function look()
    event = scheduleEvent(look, 400)
    if not g_resources.fileExists(RUN) then return end
    local ok, run = pcall(json.decode, g_resources.readFileContents(RUN))
    if not ok or type(run) ~= 'table' then return end
    local want = (run.width or 0) .. 'x' .. (run.height or 0)
    if run.width and run.height and want ~= lastSize then
        lastSize = want
        pcall(function() g_window.resize({ width = run.width, height = run.height }) end)
        if run.x and run.y then pcall(function() g_window.move({ x = run.x, y = run.y }) end) end
        return -- measured on the next look, once the window has its new size
    end
    if run.fps then pcall(function() g_app.setMaxFps(run.fps) end) end
    -- the white lines the game writes across the middle of the map ("You advanced to ...") hide the effect being
    -- filmed: kept off the picture; the chat window below still has them
    if run.quiet then pcall(function() modules.game_textmessage.messagesPanel:hide() end) end
    local view = { online = g_game.isOnline(), window = g_window.getSize(), asked = want, time = os.time() }
    local player = g_game.getLocalPlayer()
    local map = modules.game_interface and modules.game_interface.getMapPanel()
    if view.online and player and map then
        -- filmed as at midday whatever the game's hour is, so every GIF is lit the same
        if run.daylight then pcall(function() map:setMinimumAmbientLight(1) end) end
        local r, mine = map:getRect(), player:getPosition()
        local cx, cy = r.x + math.floor(r.width / 2), r.y + math.floor(r.height / 2)
        local x0, x1 = tileSpan(map, mine, cx, cy, r, true)
        local y0, y1 = tileSpan(map, mine, cx, cy, r, false)
        view.map = { x = r.x, y = r.y, width = r.width, height = r.height }
        view.pos = { x = mine.x, y = mine.y, z = mine.z }
        view.walking = player:isWalking()
        if x0 and y0 then view.tile = { x0 = x0, x1 = x1, y0 = y0, y1 = y1 } end
        local ok2, dim = pcall(function() return map:getVisibleDimension() end)
        if ok2 and dim then view.tiles = { width = dim.width, height = dim.height } end
    end
    g_resources.writeFileContents(VIEW, json.encode(view))
end

-- the moment the character's own words come back from the server (the spell's effects arrive with them): the filmer
-- reads this file's time stamp to know where in its film the cast is
local said = 0
local heard = {}
local function onTalk(name, level, mode, text)
    local player = g_game.getLocalPlayer()
    if not player or name ~= player:getName() or type(text) ~= 'string' or text:sub(1, 1) == '/' then return end
    said = said + 1
    -- every line with the client's own clock: the file's time stamp is the last line's moment, the clock gives the others
    heard[#heard + 1] = { n = said, text = text, ms = g_clock.millis() }
    while #heard > 12 do table.remove(heard, 1) end
    g_resources.writeFileContents('/fxcap_said.json', json.encode({ n = said, text = text, heard = heard }))
end

function Fxcap.init()
    -- two locks: the filming switch in the environment (set only by art/workbench/fxcap.py) and the run file. A
    -- player's client has neither, so this module never does anything there.
    local ok, on = pcall(function() return os.getenv('SPIRE_FXCAP') end)
    if not ok or on ~= '1' then return end
    if not g_resources.fileExists(RUN) then return end
    event = scheduleEvent(look, 1000)
    connect(g_game, { onTalk = onTalk })
end

function Fxcap.terminate()
    if event then removeEvent(event) end
    pcall(function() disconnect(g_game, { onTalk = onTalk }) end)
    event = nil
end
