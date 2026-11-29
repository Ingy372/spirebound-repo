-- Spirebound login screen (Jay, 2026-11-28): Grok's layered spire picture with the mist drifting and the windmill
-- turning. tools/build_login_bg.py makes the images and layers.lua (back to front, positions in pixels of the
-- 1920x1080 picture). The picture fills the screen (cropped at the edges if the screen is not 16:9) and every layer
-- is scaled and placed the same way.

local background
local clientVersionLabel
local IMG = '/client_background/img/'
local PW, PH = 1920, 1080
local placed = {}          -- every widget: { widget, x, y, w, h } in picture pixels
local drifting = {}        -- { def, parts = {two widgets side by side} }
local animated = {}        -- { def, L, cur }
local tick = nil
local scale, offX, offY = 1, 0, 0
local startMs = 0

local function place(L)
    local wpx = math.max(1, math.ceil(L.w * scale))
    local hpx = math.max(1, math.ceil(L.h * scale))
    L.widget:setMarginLeft(math.floor(offX + L.x * scale))
    L.widget:setMarginTop(math.floor(offY + L.y * scale))
    L.widget:resize(wpx, hpx)
end

local function addLayer(img, x, y, w, h)
    local widget = g_ui.createWidget('UIWidget', background)
    widget:setPhantom(true)
    widget:setFocusable(false)
    widget:addAnchor(AnchorTop, 'parent', AnchorTop)
    widget:addAnchor(AnchorLeft, 'parent', AnchorLeft)
    widget:setImageSource(IMG .. img)
    widget:setImageSmooth(false)
    local L = { widget = widget, x = x, y = y, w = w, h = h }
    table.insert(placed, L)
    place(L)
    return L
end

local function relayout()
    if not background then
        return
    end
    local bw, bh = background:getWidth(), background:getHeight()
    if bw <= 0 or bh <= 0 then
        return
    end
    scale = math.max(bw / PW, bh / PH)
    offX = (bw - PW * scale) / 2
    offY = (bh - PH * scale) / 2
    for _, L in ipairs(placed) do
        place(L)
    end
end

local function step()
    if not background or not background:isVisible() then
        return
    end
    local t = (g_clock.millis() - startMs) / 1000
    for _, D in ipairs(drifting) do
        local off = (t * D.def.drift) % PW
        D.parts[1].x = off - PW
        D.parts[2].x = off
        place(D.parts[1])
        place(D.parts[2])
        if D.def.breathe then
            local o = 0.9 + 0.1 * math.sin(2 * math.pi * t / D.def.breathe)
            D.parts[1].widget:setOpacity(o)
            D.parts[2].widget:setOpacity(o)
        end
    end
    for _, A in ipairs(animated) do
        local i = math.floor(t * A.def.fps) % A.def.frames
        if i ~= A.cur then
            A.cur = i
            A.L.widget:setImageSource(string.format('%s%s%02d', IMG, A.def.img, i))
        end
    end
end

local function startLoop()
    if tick then
        removeEvent(tick)
    end
    tick = cycleEvent(step, 40)
end

local function stopLoop()
    if tick then
        removeEvent(tick)
        tick = nil
    end
end

local function build()
    for _, def in ipairs(LAYERS) do
        if def.drift then
            local parts = {}
            for k = 1, 2 do
                parts[k] = addLayer(def.img, (k - 2) * PW, def.y, def.w + 1, def.h)
            end
            table.insert(drifting, { def = def, parts = parts })
        elseif def.frames then
            local L = addLayer(def.img .. '00', def.x, def.y, def.w, def.h)
            table.insert(animated, { def = def, L = L, cur = 0 })
        else
            addLayer(def.img, def.x, def.y, def.w, def.h)
        end
    end
    clientVersionLabel:raise()
end

-- public functions
function init()
    background = g_ui.displayUI('background')
    background:lower()
    clientVersionLabel = background:getChildById('clientVersionLabel')
    clientVersionLabel:setText(g_app.getName() .. ' ' .. g_app.getVersion())
    startMs = g_clock.millis()
    build()
    background.onGeometryChange = function() relayout() end
    relayout()

    connect(g_game, {
        onGameStart = hide,
        onGameEnd = show
    })
    if not g_game.isOnline() then
        startLoop()
    end
end

function terminate()
    disconnect(g_game, {
        onGameStart = hide,
        onGameEnd = show
    })
    stopLoop()
    background:destroy()
    background = nil
    clientVersionLabel = nil
    placed, drifting, animated = {}, {}, {}
end

function hide()
    background:hide()
    stopLoop()
end

function show()
    background:show()
    relayout()
    startLoop()
end

function hideVersionLabel()
    clientVersionLabel:hide()
end

function setVersionText(text)
    clientVersionLabel:setText(text)
end

function getBackground()
    return background
end
