-- Spirebound login screen: Jay's painting of the spire, brought to life (Jay, 2026-11-28).
-- The picture and all moving parts are made by tools/build_login_bg.py; layers.lua (generated) says where each
-- part sits, in pixels of the 1920x1080 picture. The picture fills the screen (cropped at the edges if the screen
-- is not 16:9) and every layer is scaled and placed the same way.
--
-- What moves: the floating rocks orbit the spire (passing behind and in front of it), the blue rings glow brighter
-- and dimmer in a wave that climbs the tower and bursts out of the beacon on top, mist drifts over the mountains and
-- the forest, the banner flows, the windmill turns, the heroes' cloaks and robes sway, sparkles drift across the
-- screen and a shine runs over the "Spirebound" title now and then.

local background
local clientVersionLabel
local IMG = '/client_background/img/'
local PW, PH = 1920, 1080
local layers = {}          -- every placed widget: { widget, x, y, w, h } in picture pixels
local rocks = {}
local rings = {}
local mist = {}
local sparkles = {}
local frameAnims = {}
local beam, title, orbs
local tick = nil
local scale, offX, offY = 1, 0, 0
local startMs = 0

local RING_PERIOD = 4.2     -- seconds per glow pulse
local RING_STEP = 0.14      -- each ring lights a little after the one below it
local SPARKLES = 34
local MOTES = 14

local function now()
    return (g_clock.millis() - startMs) / 1000
end

local function place(L)
    local w = L.widget
    local sx = L.scale or 1
    local wpx = math.max(1, math.floor(L.w * sx * scale + 0.5))
    local hpx = math.max(1, math.floor(L.h * sx * scale + 0.5))
    local cx = L.x + L.w / 2
    local cy = L.y + L.h / 2
    w:setMarginLeft(math.floor(offX + cx * scale - wpx / 2 + 0.5))
    w:setMarginTop(math.floor(offY + cy * scale - hpx / 2 + 0.5))
    w:resize(wpx, hpx)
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
    table.insert(layers, L)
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
    for _, L in ipairs(layers) do
        place(L)
    end
end

local function pulse(u)
    local v = 0.5 - 0.5 * math.cos(2 * math.pi * u)
    return v * v
end

-- ------------------------------------------------------------------------------------------------- the parts
local function buildRocks(front)
    -- called twice: once to make the rocks that pass behind the tower, once for those in front
    for i, r in ipairs(LAYERS.rocks) do
        local cx = r.x + r.w / 2
        local cy = r.y + r.h / 2
        local dx = cx - LAYERS.axis
        local R = math.max(math.abs(dx) * 1.12, 70)
        local a0 = math.acos(math.max(-1, math.min(1, dx / R)))   -- 0..pi: every rock starts in front
        local Ry = R * 0.11
        local rock = rocks[i] or {
            src = r, R = R, Ry = Ry, a0 = a0, cy = cy - Ry * math.sin(a0),
            speed = 2 * math.pi / (110 + R * 0.35), s0 = 1 + 0.10 * math.sin(a0),
        }
        rocks[i] = rock
        local L = addLayer(r.img, r.x, r.y, r.w, r.h, false)
        if front then
            rock.front = L
        else
            rock.back = L
            L.widget:setImageColor('#c4c8d2')
            L.widget:hide()
        end
    end
end

local function updateRocks(t)
    for _, rock in ipairs(rocks) do
        local a = rock.a0 + rock.speed * t
        local depth = math.sin(a)
        local cx = LAYERS.axis + rock.R * math.cos(a)
        local cy = rock.cy + rock.Ry * depth
        local s = (1 + 0.10 * depth) / rock.s0
        local show, hide = rock.front, rock.back
        if depth < 0 then
            show, hide = rock.back, rock.front
        end
        hide.widget:hide()
        show.widget:show()
        show.scale = s
        show.x = cx - rock.src.w / 2
        show.y = cy - rock.src.h / 2
        place(show)
    end
end

local function addFrames(def, smooth)
    local L = addLayer(def.img .. '00', def.x, def.y, def.w, def.h, smooth)
    L.anim = { name = def.img, frames = def.frames, fps = def.fps, cur = 0 }
    table.insert(frameAnims, L)
    return L
end

local function setFrame(L, i)
    if L.anim.cur ~= i then
        L.anim.cur = i
        L.widget:setImageSource(string.format('%s%s%02d', IMG, L.anim.name, i))
    end
end

local function addMist(def)
    local parts = {}
    for k = 1, 2 do
        local L = addLayer(def.img, 0, def.y, PW + 2, def.h, true)
        table.insert(parts, L)
    end
    table.insert(mist, { parts = parts, speed = def.speed })
end

local function newSparkle(S, anywhere)
    S.x = anywhere and math.random(-20, PW) or math.random(-60, -10)
    S.y = math.random(40, 1000)
    S.vx = math.random(14, 38)
    S.bob = math.random(3, 9)
    S.life = math.random(40, 90) / 10
    S.age = anywhere and math.random() * S.life or 0
    S.phase = math.random() * 6.28
    S.twinkle = math.random(5, 11)
    S.base = S.base or 1
end

local function addSparkles()
    for i = 1, SPARKLES + MOTES do
        local mote = i > SPARKLES
        local size = mote and math.random(8, 14) or math.random(5, 9)
        local L = addLayer(mote and 'mote' or 'sparkle', 0, 0, size, size, mote)
        L.widget:setOpacity(0)
        local S = { L = L, mote = mote }
        newSparkle(S, true)
        S.y0 = S.y
        table.insert(sparkles, S)
    end
end

local function updateSparkles(t, dt)
    for _, S in ipairs(sparkles) do
        S.age = S.age + dt
        if S.age >= S.life or S.x > PW + 20 then
            newSparkle(S, false)
            S.y0 = S.y
        end
        S.x = S.x + S.vx * dt
        local L = S.L
        L.x = S.x
        L.y = S.y0 + S.bob * math.sin(S.age * 1.3 + S.phase)
        local fade = math.sin(math.pi * S.age / S.life)
        local tw = S.mote and 0.55 or (0.55 + 0.45 * math.sin(S.age * S.twinkle + S.phase))
        L.widget:setOpacity(math.max(0, fade * tw * (S.mote and 0.55 or 0.9)))
        place(L)
    end
end

-- ------------------------------------------------------------------------------------------------- the loop
local lastT = 0
local function step()
    if not background or not background:isVisible() then
        return
    end
    local t = now()
    local dt = math.min(0.2, math.max(0, t - lastT))
    lastT = t

    updateRocks(t)

    for i, L in ipairs(rings) do
        local p = pulse((t - (i - 1) * RING_STEP) / RING_PERIOD)
        L.widget:setOpacity(0.10 + 0.80 * p)
    end
    local bp = pulse((t - #rings * RING_STEP - 0.15) / RING_PERIOD)
    beam.widget:setOpacity(0.30 + 0.70 * bp)
    beam.scale = 0.92 + 0.22 * bp
    place(beam)

    for _, M in ipairs(mist) do
        local off = (t * M.speed) % PW
        M.parts[1].x = off - PW
        M.parts[2].x = off
        place(M.parts[1])
        place(M.parts[2])
    end

    for _, L in ipairs(frameAnims) do
        setFrame(L, math.floor(t * L.anim.fps) % L.anim.frames)
    end

    for k, L in ipairs(orbs) do
        L.widget:setOpacity(0.30 + 0.40 * (0.5 + 0.5 * math.sin(t * (1.7 + k * 0.4) + k)))
    end

    -- a shine runs across the title every 9 seconds
    local cyc = t % 9
    local shineFrames = title.anim.frames - 1
    local f = 0
    if cyc < 1.4 then
        f = 1 + math.floor(cyc / 1.4 * shineFrames)
        if f > shineFrames then f = 0 end
    end
    setFrame(title, f)

    updateSparkles(t, dt)
end

local function startLoop()
    if tick then
        removeEvent(tick)
    end
    lastT = now()
    tick = cycleEvent(step, 33)
end

local function stopLoop()
    if tick then
        removeEvent(tick)
        tick = nil
    end
end

local function build()
    addLayer('base', 0, 0, PW, PH, false)
    buildRocks(false)
    addLayer(LAYERS.tower.img, LAYERS.tower.x, LAYERS.tower.y, LAYERS.tower.w, LAYERS.tower.h, false)
    addMist(LAYERS.mist[1])
    for _, r in ipairs(LAYERS.rings) do
        local L = addLayer(r.img, r.x, r.y, r.w, r.h, true)
        L.widget:setOpacity(0.1)
        table.insert(rings, L)
    end
    beam = addLayer(LAYERS.beam.img, LAYERS.beam.x, LAYERS.beam.y, LAYERS.beam.w, LAYERS.beam.h, true)
    buildRocks(true)
    addFrames(LAYERS.mill, false)
    addMist(LAYERS.mist[2])
    local fg = LAYERS.foreground
    addLayer(fg.img, fg.x, fg.y, fg.w, fg.h, false)
    addFrames(LAYERS.flag, false)
    addFrames(LAYERS.heroes, false)
    orbs = {}
    for _, o in ipairs(LAYERS.orbs) do
        table.insert(orbs, addLayer(o.img, o.x, o.y, o.w, o.h, true))
    end
    local td = LAYERS.title
    title = addLayer(td.img .. '00', td.x, td.y, td.w, td.h, true)
    title.anim = { name = td.img, frames = td.frames, cur = 0 }
    addSparkles()
    clientVersionLabel:raise()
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
    layers, rocks, rings, mist, sparkles, frameAnims = {}, {}, {}, {}, {}, {}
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
