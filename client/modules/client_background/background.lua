-- Spirebound login screen. Jay, 2026-12-08: the real artwork, "motion and visual heavy"; one picture he made with
-- Grok, cut into moving layers by tools/make_login_art.py (images and layers.lua). The builders below are the ones
-- from the 2026-11-28 screen ("Switch them all on"). Positions are pixels of the 1920x1080 picture; the picture fills
-- the screen (cropped at the edges if the screen is not 16:9) and every layer is scaled and placed the same way.

local background
local clientVersionLabel
local IMG = '/client_background/img/'
local PW, PH = 1920, 1080
local placed = {}
local updaters = {}
local tick = nil
local scale, offX, offY = 1, 0, 0
local startMs = 0
local lastT = 0

-- ------------------------------------------------------------------------------------------------- placing
-- L = { widget, x, y, w, h, s (scale), ax, ay (point the scale grows from; default the middle) }
local function place(L)
    local s = L.s or 1
    local ax = L.ax or (L.x + L.w / 2)
    local ay = L.ay or (L.y + L.h / 2)
    local x = ax + (L.x - ax) * s
    local y = ay + (L.y - ay) * s
    L.widget:setMarginLeft(math.floor(offX + x * scale))
    L.widget:setMarginTop(math.floor(offY + y * scale))
    L.widget:resize(math.max(1, math.ceil(L.w * s * scale)), math.max(1, math.ceil(L.h * s * scale)))
end

local function addLayer(img, x, y, w, h, smooth)
    local widget = g_ui.createWidget('UIWidget', background)
    widget:setPhantom(true)
    widget:setFocusable(false)
    widget:addAnchor(AnchorTop, 'parent', AnchorTop)
    widget:addAnchor(AnchorLeft, 'parent', AnchorLeft)
    widget:setImageSource(IMG .. img)
    widget:setImageSmooth(smooth and true or false)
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

local function rand(a, b)
    return a + math.random() * (b - a)
end

-- the shared pulse: rings, bloom, crown flare, sparks and the logo glow breathe as one (Grok: 3 s, peak at 1.5 s)
local function sharedPulse(t)
    return (0.5 - 0.5 * math.cos(2 * math.pi * t / 3)) ^ 1.3
end

-- ------------------------------------------------------------------------------------------------- the parts
local builders = {}

function builders.static(d)
    addLayer(d.img, d.x, d.y, d.w, d.h)
end

function builders.pulse(d)
    local L = addLayer(d.img, d.x, d.y, d.w, d.h, true)
    if d.grow > 0 then
        L.ax, L.ay = d.cx, d.cy
    end
    table.insert(updaters, function(t)
        local p
        if d.clock == 'shared' then
            p = sharedPulse(t)
        else
            p = 0.5 - 0.5 * math.cos(2 * math.pi * t / d.period)
        end
        L.widget:setOpacity(d.lo + (d.hi - d.lo) * (p ^ d.power))
        if d.grow > 0 then
            L.s = 1 + d.grow * p
            place(L)
        end
    end)
end

-- a seamless strip drawn twice, side by side. The two copies meet edge to edge in screen pixels: overlapping them
-- (even by one pixel) drew that column twice and showed as a thin bright line drifting across (Jay, 2026-11-28).
function builders.drift(d)
    local a = addLayer(d.img, -PW, d.y, PW, d.h)
    local b = addLayer(d.img, 0, d.y, PW, d.h)
    table.insert(updaters, function(t)
        local off = (t * d.speed) % PW
        a.x, b.x = off - PW, off
        place(a)
        local wpx = math.floor(PW * scale + 0.5)
        local left = math.floor(offX + (off - PW) * scale)
        local top = math.floor(offY + d.y * scale)
        local hpx = math.max(1, math.ceil(d.h * scale))
        a.widget:setMarginLeft(left)
        a.widget:resize(wpx, hpx)
        b.widget:setMarginLeft(left + wpx)
        b.widget:setMarginTop(top)
        b.widget:resize(wpx, hpx)
        if d.breathe > 0 then
            local o = 0.9 + 0.1 * math.sin(2 * math.pi * t / d.breathe)
            a.widget:setOpacity(o)
            b.widget:setOpacity(o)
        end
    end)
end

function builders.frames(d)
    local L = addLayer(d.img .. '00', d.x, d.y, d.w, d.h)
    local cur = 0
    table.insert(updaters, function(t)
        local i = math.floor(t * d.fps) % d.frames
        if i ~= cur then
            cur = i
            L.widget:setImageSource(string.format('%s%s%02d', IMG, d.img, i))
        end
    end)
end

-- rocks orbit the spire: x = cx + rx cos a, y = cy - ry sin a; depth = sin a; near side (depth > 0) in front of
-- the spire, far side behind it, smaller and hazier (Grok's orbit rule)
local rockWidgets = {}
function builders.rocks(d)
    for i, r in ipairs(ROCKS) do
        rockWidgets[i] = rockWidgets[i] or {}
        local L = addLayer(d.side == 'back' and (r.img .. 'b') or r.img, 0, 0, r.w, r.h)
        L.widget:hide()
        rockWidgets[i][d.side] = L
    end
    if d.side == 'front' then
        table.insert(updaters, function(t)
            for i, r in ipairs(ROCKS) do
                local a = r.phase + 2 * math.pi * t / r.period
                local depth = math.sin(a)
                local show = rockWidgets[i][depth > 0 and 'front' or 'back']
                local hide = rockWidgets[i][depth > 0 and 'back' or 'front']
                hide.widget:hide()
                show.widget:show()
                show.s = r.scale * (1 + 0.20 * depth)
                show.x = r.cx + r.rx * math.cos(a) - r.w / 2
                show.y = r.cy - r.ry * math.sin(a) - r.h / 2
                place(show)
            end
        end)
    end
end

-- a small pool of sprites that live, move and fade; spawn(P, t) sets one up, move(P, t, dt) returns its opacity
local function pool(count, img, size, spawn, move)
    local items = {}
    for i = 1, count do
        local L = addLayer(img, 0, 0, size, size)
        L.widget:setOpacity(0)
        local P = { L = L, age = 0, life = 1, i = i }
        spawn(P, 0, true)
        table.insert(items, P)
    end
    table.insert(updaters, function(t, dt)
        for _, P in ipairs(items) do
            P.age = P.age + dt
            if P.age >= P.life then
                spawn(P, t, false)
            end
            local o = move(P, t, dt)
            P.L.widget:setOpacity(math.max(0, math.min(1, o)))
            place(P.L)
        end
    end)
end

-- cyan sparks rise from the crown and along the rings, brighter on the pulse
function builders.sparks(d)
    local function spawn(P, t, first)
        if math.random() < 0.25 then
            P.x, P.y = CRYSTAL[1] + rand(-8, 8), CRYSTAL[2] + rand(-4, 8)
        else
            local ring = RINGS[math.random(#RINGS)]
            local a = rand(0, math.pi)                            -- the near (upper) arc
            if d and d.lower then
                a = -a                                            -- below the centre: sparks rise through the map
            end
            P.x, P.y = ring.cx + ring.rx * math.cos(a), ring.cy - ring.ry * math.sin(a)
        end
        P.vy, P.vx = rand(18, 32), rand(-4, 4)
        P.life = rand(1.8, 3.0)
        P.age = first and rand(0, P.life) or 0
        local big = math.random() < 0.3
        P.L.widget:setImageSource(IMG .. (big and 'spark_cyan_big' or 'spark_cyan_small'))
        P.L.w, P.L.h = big and 8 or 6, big and 8 or 6
        P.x0, P.y0 = P.x, P.y
    end
    local function move(P, t)
        P.L.x = P.x0 + P.vx * P.age - P.L.w / 2
        P.L.y = P.y0 - P.vy * P.age - P.L.h / 2
        local u = P.age / P.life
        local fade = math.min(1, P.age / 0.2) * math.min(1, (1 - u) / 0.4)
        return fade * (0.3 + 0.7 * sharedPulse(t))
    end
    pool(16, 'spark_cyan_small', 6, spawn, move)
end

-- chimney smoke: puffs rise and drift right, growing (puff 0 -> 1 -> 2) and fading
function builders.smoke()
    local function spawn(P, t, first)
        local e = SMOKE[(P.i - 1) % #SMOKE + 1]
        P.x0, P.y0 = e[1], e[2]
        P.rise = rand(10, 16)
        P.life = rand(4, 6)
        P.age = first and ((math.floor((P.i - 1) / #SMOKE)) * 0.9 + rand(0, 0.3)) % P.life or 0
        P.stage = -1
    end
    local function move(P)
        local u = P.age / P.life
        local stage = math.min(2, math.floor(u * 3))
        if stage ~= P.stage then
            P.stage = stage
            local size = ({ 14, 22, 30 })[stage + 1]
            P.L.widget:setImageSource(IMG .. 'smoke' .. stage)
            P.L.w, P.L.h = size, size
        end
        P.L.x = P.x0 + 6 * P.age - P.L.w / 2
        P.L.y = P.y0 - P.rise * P.age - P.L.h / 2
        return (1 - u) * math.min(1, P.age / 0.4) * 0.85
    end
    pool(24, 'smoke0', 14, spawn, move)
end

-- a flock of five birds crosses the sky about once a minute, flapping
function builders.birds()
    local birds = {}
    for i = 1, 5 do
        birds[i] = addLayer('bird0', -200, 0, 22, 12)
    end
    local offsets = { { 0, 0 }, { -26, 10 }, { -30, -9 }, { -54, 18 }, { -58, -16 } }
    local frame = -1
    table.insert(updaters, function(t)
        local cycle = math.floor(t / 70)
        local x = -120 + 35 * (t % 70)
        local baseY = 150 + ((cycle * 37) % 150)
        local f = math.floor(t / 0.11) % 4
        for i, L in ipairs(birds) do
            L.x = x + offsets[i][1]
            L.y = baseY + offsets[i][2] + 3 * math.sin(t * 2 + i)
            place(L)
        end
        if f ~= frame then
            frame = f
            for i, L in ipairs(birds) do
                L.widget:setImageSource(IMG .. 'bird' .. ((f + i) % 4))
            end
        end
    end)
end

-- the distant dragon flies across the sky now and then, right to left (it faces left), wings beating; it passes
-- behind the spire (Jay, 2026-11-28: "can we get the dragon animated and flying the same way we have the birds")
function builders.dragon(d)
    local L = addLayer('dragon0', -400, 0, d.w, d.h)
    local PERIOD, SPEED = 110, 26
    local frame = -1
    table.insert(updaters, function(t)
        local cycle = math.floor((t + 40) / PERIOD)
        local u = (t + 40) % PERIOD
        L.x = PW + 40 - SPEED * u
        L.y = 210 + ((cycle * 53) % 90) + 8 * math.sin(u * 0.9)
        place(L)
        local f = math.floor(u / 0.14) % d.frames
        if f ~= frame then
            frame = f
            L.widget:setImageSource(IMG .. 'dragon' .. f)
        end
    end)
end

-- gold motes float in the sunlit left half: drift right, bob and twinkle
function builders.motes(d)
    local X1, Y0, Y1 = d.x1 or 1000, d.y0 or 160, d.y1 or 1000
    local function spawn(P, t, first)
        P.x0 = first and rand(0, X1) or rand(-20, 200)
        P.y0 = rand(Y0, Y1)
        P.life = rand(10, 25)
        P.age = first and rand(0, P.life) or 0
        P.bob = rand(3, 6)
        P.twinkle = rand(1.5, 3.5)
        P.phase = rand(0, 6.28)
        local big = math.random() < 0.35
        P.L.widget:setImageSource(IMG .. (big and 'mote_gold_big' or 'mote_gold_small'))
        P.L.w, P.L.h = big and 8 or 6, big and 8 or 6
    end
    local function move(P)
        P.L.x = P.x0 + 8 * P.age
        P.L.y = P.y0 + 6 * math.sin(2 * math.pi * P.age / P.bob + P.phase)
        local u = P.age / P.life
        local edge = math.min(1, u / 0.1, (1 - u) / 0.1, (X1 - P.L.x) / 80)
        return edge * (0.55 + 0.45 * math.sin(2 * math.pi * P.age / P.twinkle + P.phase))
    end
    pool(40, 'mote_gold_small', 6, spawn, move)
end

-- petals and leaves blow across the foreground, tumbling
function builders.petals(d)
    local function spawn(P, t, first)
        P.kind = (P.i % 2 == 0) and 'leaf' or 'petal'
        P.speed = rand(40, 70)
        P.y0 = rand(d.y0 or 560, d.y1 or 980)
        P.life = (PW + 60) / P.speed
        P.age = first and rand(0, P.life) or 0
        P.phase = rand(0, 6.28)
        P.frame = -1
    end
    local function move(P)
        P.L.x = -30 + P.speed * P.age
        P.L.y = P.y0 + 10 * math.sin(P.age * 2.2 + P.phase)
        local f = math.floor(P.age / 0.15) % 4
        if f ~= P.frame then
            P.frame = f
            P.L.widget:setImageSource(IMG .. P.kind .. f)
        end
        return 1
    end
    pool(7, 'petal0', 6, spawn, move)
end

-- ------------------------------------------------------------------------------------------------- the loop
local function step()
    if not background or not background:isVisible() then
        return
    end
    local t = (g_clock.millis() - startMs) / 1000
    local dt = math.min(0.25, math.max(0, t - lastT))
    lastT = t
    for _, u in ipairs(updaters) do
        u(t, dt)
    end
end

local function startLoop()
    if tick then
        removeEvent(tick)
    end
    lastT = (g_clock.millis() - startMs) / 1000
    tick = cycleEvent(step, 33)
end

local function stopLoop()
    if tick then
        removeEvent(tick)
        tick = nil
    end
end

local function build()
    for _, d in ipairs(LAYERS) do
        builders[d.kind](d)
    end
    clientVersionLabel:raise()
    step()
end

-- public functions
function init()
    background = g_ui.displayUI('background')
    background:lower()
    clientVersionLabel = background:getChildById('clientVersionLabel')
    clientVersionLabel:setText(g_app.getName() .. ' ' .. g_app.getVersion())
    startMs = g_clock.millis()
    math.randomseed(os.time())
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
    placed, updaters, rockWidgets = {}, {}, {}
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
