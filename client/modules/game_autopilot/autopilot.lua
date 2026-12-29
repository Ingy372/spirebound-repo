-- Spirebound test autopilot. Plays a test route by itself and writes what happened to a log, so Claude can test a
-- hunting ground without clicking through the client one screenshot at a time.
--
-- Does nothing unless tools/autopilot.py has put a run file at modules/game_autopilot/run.json (never committed).
-- The run file: { "account", "password", "character", "exit": true, "steps": [ ... ] }. Steps:
--   { "do": "jump", "to": [x, y, z] }             test-character jump (/pilot, dev account only)
--   { "do": "heal" }                              full health and mana (/pilot heal)
--   { "do": "walk", "to": [x, y, z], "fight": true, "arrive_z": 8, "timeout": 90 }
--                                                 walk there, fighting whatever comes close on the way
--   { "do": "hunt", "seconds": 60, "radius": 7 }  attack the nearest monster in sight, again and again
--   { "do": "wait", "seconds": 5 }
--   { "do": "shot", "name": "yard" }              screenshot
--   { "do": "say", "text": "!hunt" }
--   { "do": "npc", "text": "trade" }              after "hi": talk to the NPC in the NPCs channel
--   { "do": "rune", "id": 3180, "ahead": 2 }        (PvP tests) use a rune on the tile ahead
--   { "do": "use", "at": [x, y, z] }              use the thing on top of a nearby tile (a stone, a lever)
--   { "do": "botguard" }                          (M5) log the player-fight lock and the bot guard's state
--   { "do": "bot", "on": true }                   (M5) switch the built-in bot on (or off) for this character
--   { "do": "react", "text": "quickstep", "seconds": 40 }  (PvP tests) say it whenever you get held
--   { "do": "cast", "text": "inferno core", "target": true, "face": "target", "shots": [0.25, 0.75], "gap": 2.3 }
--                                                 (spell tests) target the nearest monster without chasing it if
--                                                 "target", say the words, take screenshots that many seconds after,
--                                                 move on after "gap" seconds; every server message is logged;
--                                                 "target": "player" targets the nearest other player instead
-- The log (autopilot_log.txt in the client's settings folder) has a line per event, a sample every 2 seconds and a
-- summary per step: monsters in sight, monsters next to you, damage taken, kills, potions.

Autopilot = {}

local RUN = '/game_autopilot/run.json'
local LOG = '/autopilot_log.txt'
local TICK = 250 -- ms
local stepXp
local POTION = 266 -- health potion
local MANA_POTION = 268
local NEAR = 2 -- a monster this close (tiles) gets fought on a walk

local plan, lines, t0
-- (Jay, 2026-12-22: five clients made his PC "lag hard") a night tester draws 10 frames a second in a small window
-- with no sound; other runs keep 30. A sample is low under two thirds of the cap.
local function fpsCap() return plan and plan.fair and (plan.fps or 10) or 30 end
local idx, step, stepT, stepData
local tickEvent, loginEvent
local tick -- (defined below; finish() restarts it while a night client waits to log out)
local st, total
local lastPotion, lastSample, lastHp = 0, 0, nil
local lastBackpackOpen = 0 -- (PL2 raid) when the backpack was last asked open
-- the fight kit (Jay, 2026-11-25: the pilot only swung its weapon, so kill speed and mana use were never measured):
-- what this character can cast, from "/pilot fightkit"; asked at login and after every level change
local kit, kitAsked, lastAttackCast, lastHealCast, lastManaPotion = nil, 0, 0, 0, 0
-- Jay, 2026-12-22 ("keeps spamming the same thing"): on a server without test commands "/pilot fightkit" is ordinary
-- speech. Ask at most FIGHTKIT_TRIES times without an answer, then give up with one report line and never say it again
-- (checked by python tools/autopilot.py --selftest).
local FIGHTKIT_TRIES = 3
local kitTries, kitGaveUp = 0, false
local ready = {}
local finished = false

-- (night run) every say goes through talk(): a fair run never sends a test command ("/pilot ...")
local function talk(text)
    if plan and plan.fair and text:sub(1, 1) == '/' then
        if lines then lines[#lines + 1] = 'FAIRNESS: refused to send ' .. text end
        return
    end
    g_game.talk(text)
end

local function now()
    return g_clock.millis() / 1000
end

local function flush()
    g_resources.writeFileContents(LOG, table.concat(lines, '\n') .. '\n')
end

local function log(s)
    lines[#lines + 1] = string.format('%7.1f  %s', now() - t0, s)
    flush()
end

local function fmtPos(p)
    return p and string.format('(%d, %d, %d)', p.x, p.y, p.z) or '(?)'
end

local function toPos(t)
    return { x = t[1], y = t[2], z = t[3] }
end

local function dist(a, b)
    return math.max(math.abs(a.x - b.x), math.abs(a.y - b.y))
end

-- a party member's shield over its head (the chase step uses it too, so it stands up here)
local function isParty(shield)
    return shield == ShieldBlue or shield == ShieldBlueSharedExp or shield == ShieldBlueNoSharedExpBlink
        or shield == ShieldBlueNoSharedExp or shield == ShieldYellow or shield == ShieldYellowSharedExp
        or shield == ShieldYellowNoSharedExpBlink or shield == ShieldYellowNoSharedExp
end

-- (the raid session's Axe-Lord fights, 2026-12-22) the steps of a walk the client's own path finder can make now, with
-- creatures in the way counted as walls (as the game counts them), or nil: in a corner with the boss between it and the
-- open floor, the Ranger chose a free tile beyond the boss and tried to step back through him for 4 seconds and died.
-- When this cannot say (an older build), it answers with the straight-line distance, as before.
local function walkSteps(from, to, most)
    local ok, dirs, result = pcall(function() return g_map.findPath(from, to, 2000, 0) end)
    if not ok or type(dirs) ~= 'table' then return dist(from, to) end
    if result ~= nil and result ~= 0 then return nil end
    if #dirs == 0 or #dirs > (most or 8) then return nil end
    return #dirs
end

local function newStats()
    return { samples = 0, seenSum = 0, seenMax = 0, nextMax = 0, nextSum = 0, dmg = 0, kills = 0, potions = 0, minHp = 100,
        casts = 0, mana = 0, manaPots = 0 }
end

local PEACEFUL_NAMES = { ['highland roe'] = true, ['fell wether'] = true, ['heath grouse'] = true }
local function PEACEFUL(name)
    local n = (name or ''):lower()
    return PEACEFUL_NAMES[n] or n:find('fell pony', 1, true) ~= nil
end

-- creatures the game said may not be attacked (The First Saddle's led pony, which is the player's own: proof f2_stable,
-- 2026-12-09, the walk home tried four times a second for ten minutes); never targeted again this session
local noAttack = {}

local function monsters(player)
    local pos = player:getPosition()
    local out = {}
    for _, c in ipairs(g_map.getSpectators(pos, false) or {}) do
        local p = c:getPosition()
        local mine = (c.getMasterId and c:getMasterId() == player:getId())
            or (CreatureTypeSummonOwn and c.getType and c:getType() == CreatureTypeSummonOwn)
        -- Floor 2's peaceful animals only when the step hunts a herd on purpose (head.py floor2_life: "herd": true)
        local peaceful = PEACEFUL(c:getName()) and not (step and step.herd)
        if c:isMonster() and not mine and not peaceful and not noAttack[c:getId()] and p and p.z == pos.z and c:getHealthPercent() > 0 then -- (never your own companion)
            out[#out + 1] = { c = c, d = dist(p, pos) }
        end
    end
    table.sort(out, function(a, b) return a.d < b.d end)
    return out
end

-- other players in sight, nearest first (PvP spell tests)
local function players(player)
    local pos = player:getPosition()
    local out = {}
    for _, c in ipairs(g_map.getSpectators(pos, false) or {}) do
        local p = c:getPosition()
        if c:isPlayer() and not c:isLocalPlayer() and p and p.z == pos.z then
            out[#out + 1] = { c = c, d = dist(p, pos) }
        end
    end
    table.sort(out, function(a, b) return a.d < b.d end)
    return out
end

local function summary(s, title)
    local avg = s.samples > 0 and s.seenSum / s.samples or 0
    local avgNext = s.samples > 0 and s.nextSum / s.samples or 0
    return string.format('%s: in sight max %d (avg %.1f), next to you max %d (avg %.1f), damage taken %d, kills %d, potions %d, lowest health %d%%, spells %d, mana spent %d, mana potions %d',
        title, s.seenMax, avg, s.nextMax, avgNext, s.dmg, s.kills, s.potions, s.minHp, s.casts, s.mana, s.manaPots)
end

local function finish(reason)
    if finished then return end
    finished = true
    if step then
        log('== step ' .. idx .. ' ended early (' .. reason .. ')')
        log(summary(st, '   step ' .. idx))
    end
    log(summary(total, 'WHOLE RUN'))
    if plan.fair then
        for _, l in ipairs(NightHands.report()) do log('spell use: ' .. l) end
        log(string.format('frames: lowest %s per second, %d samples low (under two thirds of the cap)', tostring(total.fpsMin), total.lowFps or 0))
    end
    log('DONE ' .. reason)
    -- (night run, 2026-12-22) a fair client may not jump home, and a logout in a fight is refused ("You may not logout
    -- during or immediately after a fight!"): the character then stood with no one playing it and was killed, 11 of
    -- 41 band-run deaths. So it plays on (fights back, heals, drinks, steps away) and asks to log out every 3 seconds
    -- until the game lets it go, for at most 2 minutes, and only then closes.
    if plan.fair and plan.exit ~= false and g_game.isOnline() then
        step, stepT, stepData = { ['do'] = 'outlast' }, now(), {}
        local since = now()
        local function leave()
            if not g_game.isOnline() then
                log('logged out after ' .. math.floor(now() - since) .. ' s')
                if tickEvent then removeEvent(tickEvent) tickEvent = nil end
                return scheduleEvent(function() g_app.exit() end, 500)
            end
            if now() - since > 120 then
                log('still not allowed to log out after 120 s: closing anyway')
                return scheduleEvent(function() g_app.exit() end, 500)
            end
            g_game.safeLogout()
            scheduleEvent(leave, 3000)
        end
        if not tickEvent then tickEvent = scheduleEvent(tick, TICK) end
        return leave()
    end
    if tickEvent then removeEvent(tickEvent) tickEvent = nil end
    -- a character still in a fight stays in the game after its client closes (and spoils the next test run), so test
    -- characters first jump home to Hearthgate (a safe zone) and log out from there
    local name = g_game.isOnline() and g_game.getCharacterName() or ''
    local home = plan.home ~= false and not plan.fair and (name:find('^Pilot ') or name:find('^Spell '))
    if home then talk('/pilot jump 1225, 1279, 7') end
    scheduleEvent(function() if g_game.isOnline() then g_game.safeLogout() end end, home and 1500 or 0)
    if plan.exit ~= false then
        scheduleEvent(function() g_app.exit() end, home and 4500 or 3000)
    end
end

local function describe(s)
    local d = s['do']
    if s.to then d = d .. ' to ' .. fmtPos(toPos(s.to)) end
    if s.seconds then d = d .. ' for ' .. s.seconds .. 's' end
    if s.name then d = d .. ' "' .. s.name .. '"' end
    if s.text then d = d .. ' "' .. s.text .. '"' end
    return d
end

-- ---------------------------------------------------------------- live mode (tools/grok_tester.py)
-- With "live": true in the run file, the steps are not a fixed route: when the queued steps run out, the client writes
-- autopilot_state.json (and a screenshot) to its settings folder and waits for autopilot_cmd.json from the script,
-- { "seq": n, "steps": [...] } or { "seq": n, "stop": true }. The script decides each move (a Grok play tester).
local CMD, STATE = '/autopilot_cmd.json', '/autopilot_state.json'
local liveSeq, recent = 0, {}
local diedCount, diedLive, foodEaten, reconnecting = 0, false, 0, false

local function remember(s)
    recent[#recent + 1] = s
    if #recent > 40 then table.remove(recent, 1) end
end

-- (guided test, 2026-12-28) a book-like text window the server opens (!rules, !top, a board): its words are heard too
local function onBook(id, itemId, maxLength, text)
    local s = tostring(text or ''):gsub('%s+', ' ')
    if s ~= '' then remember('window: ' .. s:sub(1, 600)); log('window: ' .. s:sub(1, 600)) end
end

-- HL13: the last window with choices the server sent (a Waycrystal's "Where to?"), answered by the "modal" step
local lastModal = nil
local function onModal(id, title, message, buttons, enterButton, escapeButton, choices, priority)
    lastModal = { id = id, title = title or '', buttons = buttons or {}, choices = choices or {}, at = os.clock() }
    local names = {}
    for _, c in ipairs(lastModal.choices) do names[#names + 1] = tostring(c[2]) end
    remember('dialog: ' .. lastModal.title .. ': ' .. table.concat(names, ' | '))
end

-- open the backpack only when it is shut: g_game.open on an open bag shuts it, and with the bag shut the tester counts no
-- potions and will not drink (Arbiter request 11, 2026-12-23: an Arcanist died twice on Strider Flats with a full bag).
-- Returns true when it asked the bag open.
local function backpackIsOpen(player)
    local bp = player and player:getInventoryItem(InventorySlotBack)
    if not bp then return true, nil end
    for _, c in pairs(g_game.getContainers()) do
        local ci = c:getContainerItem()
        if ci and ci:getId() == bp:getId() then return true, bp end
    end
    return false, bp
end

local function openBackpack(player)
    local bpOpen, bp = backpackIsOpen(player)
    if bp and not bpOpen then -- (also when another container, a Ranger's quiver, is open: PL2 raid)
        lastBackpackOpen = now()
        g_game.open(bp, nil)
        return true
    end
    return false
end

local function itemName(it)
    local ok, md = pcall(function() return it:getMarketData() end)
    if ok and md and md.name and md.name ~= '' then return md.name end
    return 'item ' .. it:getId()
end

local function writeState(reason)
    local p = g_game.getLocalPlayer()
    if not p then return end
    local pos = p:getPosition()
    local around = {}
    for _, c in ipairs(g_map.getSpectators(pos, false) or {}) do
        if c ~= p then
            local cp = c:getPosition()
            around[#around + 1] = { name = c:getName(), kind = c:isMonster() and 'monster' or (c:isNpc() and 'npc' or 'player'),
                dx = cp.x - pos.x, dy = cp.y - pos.y, dz = cp.z - pos.z, health = c:getHealthPercent(),
                look = c:getOutfit().type, dir = c:getDirection(), walking = c:isWalking() }   -- (PL5 check, 2026-12-24) the look number, facing and walk
        end
    end
    local bag = {}
    -- a tester needs to see its potions and loot: open the backpack (shows from the next state on)
    -- (PL2 raid, 2026-12-23) whenever the backpack itself is not open, not only when nothing is: a Ranger with its
    -- quiver open never opened its backpack, so it counted 0 potions and drank none in a whole boss fight
    if now() - (lastBackpackOpen or 0) > 5 then openBackpack(p) end
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            bag[#bag + 1] = itemName(it) .. (it:getCount() > 1 and (' x' .. it:getCount()) or '')
        end
    end
    local worn = {}
    for slot = 1, 11 do
        local it = p:getInventoryItem(slot)
        if it then worn[#worn + 1] = itemName(it) end
    end
    local shot = string.format('autopilot_live_%s%d.png', plan.tag and (plan.tag .. '_') or '', liveSeq)
    g_app.doScreenshot(shot)
    local state = { seq = liveSeq, reason = reason, x = pos.x, y = pos.y, z = pos.z,
        health = p:getHealth(), maxHealth = p:getMaxHealth(), mana = p:getMana(), maxMana = p:getMaxMana(),
        level = p:getLevel(), experience = p:getExperience(), vocation = p:getVocation(), soul = p:getSoul(),
        attacking = g_game.isAttacking(), around = around, backpack = bag, worn = worn, messages = recent, screenshot = shot,
        shield = p:getShield(), died = diedCount, food = foodEaten }
    if plan.fair then
        local ids = {}
        for _, c in pairs(g_game.getContainers()) do
            for _, it in ipairs(c:getItems()) do ids[#ids + 1] = { it:getId(), it:getCount() } end
        end
        state.bagIds, state.cap, state.fps = ids, p:getFreeCapacity(), g_app.getFps and g_app.getFps() or 0
        state.spells, state.notes, state.lootValue = NightHands.spellTable(), NightHands.notes, NightHands.lootValue()
        state.kit = kit and NightHands.describeKit(kit) or ''
        state.fpsMin, state.lowFps, state.kills = total.fpsMin, total.lowFps or 0, total.kills
        state.potions, state.manaPots, state.casts = total.potions, total.manaPots, total.casts
        -- (2026-12-22) fights lost (the head takes the tester off that ground) and its whole capacity (the supplies table)
        state.fightsLost = total.fightsLost or 0
        state.capTotal = (function() local ok, v = pcall(function() return p:getTotalCapacity() end); return ok and v or nil end)()
        -- HL13: in a protection zone (a town, Floor 2's arrival ledge): the testers check the ledge is safe
        state.pz = PlayerStates and PlayerStates.Pz and bit.band(p:getStates(), PlayerStates.Pz) > 0 or false
        NightHands.notes = {}
    end
    recent = {}
    g_resources.writeFileContents(STATE, json.encode(state))
    log('live: state ' .. liveSeq .. ' written (' .. tostring(reason) .. ')')
end

local function nextStep()
    if step then
        log(string.format('== step %d done in %.0fs', idx, now() - stepT))
        log(summary(st, '   step ' .. idx))
        local lp = g_game.getLocalPlayer()
        if lp and stepXp then -- (playthroughs) experience per step, for experience per hour
            log(string.format('   xp step %d: +%d experience, level %d', idx, lp:getExperience() - stepXp, lp:getLevel()))
        end
    end
    stepXp = g_game.getLocalPlayer() and g_game.getLocalPlayer():getExperience()
    idx = idx + 1
    step = plan.steps[idx]
    if not step and plan.live then
        writeState('ready')
        step = { ['do'] = 'live_wait' }
    end
    if not step then
        return finish('route complete')
    end
    stepT, st, stepData = now(), newStats(), {}
    log('== step ' .. idx .. ': ' .. describe(step) .. (step.note and ('  [' .. step.note .. ']') or ''))
end

-- fight the nearest monster within `radius`; true while busy fighting
local function fight(player, radius)
    if g_game.isAttacking() then
        local t = g_game.getAttackingCreature()
        if t and t:getHealthPercent() > 0 then return true end
    end
    local list = monsters(player)
    if list[1] and list[1].d <= radius then
        -- casters (Arcanist, Mystic) hold their ground and cast from range instead of walking into melee
        -- (triage 2026-12-07) by class NAME: getVocation() is the client's number (Vanguard 1, Ranger 2, Arcanist 3,
        -- Mystic 4), and the old server-number test made the Vanguard stand still and walked the casters into melee
        local cls = NightHands and NightHands.VOCN[player:getVocation()]
        -- round 7 (2026-12-08): a Ranger shoots from range in every mode (it chased into melee unless on a night run)
        local caster = cls == 'Arcanist' or cls == 'Mystic' or cls == 'Ranger'
        g_game.setChaseMode((caster or plan.ranged or (step and step.stand)) and DontChase or ChaseOpponent)
        g_game.attack(list[1].c)
        return true
    end
    return false
end

local handlers = {}
local charlistPending = false

-- G12b: log out to the character list (the client asks the login service again) and write down what the list shows
-- for this character; the run ends there. { "do": "charlist" } (last step)
function handlers.charlist()
    if not stepData.sent then
        stepData.sent = true
        charlistPending = true
        log('charlist: logging out to the character list')
        g_game.safeLogout()
    end
end

local function readCharlist(tries)
    local chars = rootWidget:recursiveGetChildById('charactersWindow')
    local list = chars and chars:isVisible() and chars:getChildById('characters')
    if not list then
        if (tries or 0) < 20 then return scheduleEvent(function() readCharlist((tries or 0) + 1) end, 500) end
        log('charlist: the character list never showed')
        return finish('route complete')
    end
    for _, w in ipairs(list:getChildren()) do
        if w.characterName == plan.character then
            local out = {}
            local function texts(x)
                local t = x.getText and x:getText()
                if t and t ~= '' then out[#out + 1] = t end
                for _, c in ipairs(x:getChildren()) do texts(c) end
            end
            texts(w)
            log('charlist ' .. plan.character .. ': ' .. table.concat(out, ' | '))
        end
    end
    finish('route complete')
end

-- FD3 (the Oathroom): wait until the server says something, re-doing a little on the way:
-- { "do": "until", "text": "inside the oath hall", "seconds": 180, "every": 9, "hold": [x, y, z], "use": [x, y, z] }
-- every "every" seconds: jump back onto "hold" (test characters only) and use the thing at "use" (a lever)
handlers["until"] = function(player)
    Autopilot.heard = Autopilot.heard or {}
    -- (from the start of the run: the line may come while an earlier step is still running)
    if not stepData.mark then stepData.mark = (step.since_step and #Autopilot.heard + 1) or 1; stepData.next = 0 end
    for k = stepData.mark, #Autopilot.heard do
        if Autopilot.heard[k]:find(step.text, 1, true) then
            log('until: heard "' .. step.text .. '"')
            nextStep()
            return
        end
    end
    if now() - stepT >= (step.seconds or 60) then
        log('until: never heard "' .. step.text .. '"')
        nextStep()
        return
    end
    if now() >= stepData.next then
        stepData.next = now() + (step.every or 9)
        if step.hold then
            local h = toPos(step.hold)
            local p = player:getPosition()
            if dist(p, h) ~= 0 or p.z ~= h.z then talk(string.format('/pilot jump %d, %d, %d', h.x, h.y, h.z)) end
        end
        if step.use then
            local tile = g_map.getTile(toPos(step.use))
            local thing = tile and tile:getTopUseThing()
            if thing then g_game.use(thing) end
        end
    end
end

function handlers.jump(player)
    local to = toPos(step.to)
    if not stepData.sent then
        talk(string.format('/pilot jump %d, %d, %d', to.x, to.y, to.z))
        stepData.sent = true
    elseif dist(player:getPosition(), to) == 0 and player:getPosition().z == to.z then
        nextStep()
    elseif now() - stepT > 5 then
        log('could not jump (is this a Pilot character on the dev account?)')
        finish('jump failed')
    end
end

-- show a chat tab, e.g. { "do": "console", "tab": "Server Log" } (to screenshot what the game wrote there)
function handlers.console()
    local c = modules.game_console
    local tab = c and c.getTab and c.getTab(step.tab or 'Server Log')
    if tab and c.consoleTabBar then
        c.consoleTabBar:selectTab(tab)
        log('console tab: ' .. tostring(step.tab or 'Server Log'))
    else
        log('console tab not found: ' .. tostring(step.tab))
    end
    nextStep()
end

-- drink a health potion on yourself, as a player does with "Use with..." (the yard's potion gate)
function handlers.drink(player)
    if not stepData.sent then
        g_game.useInventoryItemWith(step.id or POTION, player)
        log('drank item ' .. tostring(step.id or POTION))
        stepData.sent = now()
    elseif now() - stepData.sent > 1 then
        nextStep()
    end
end

function handlers.heal()
    if not stepData.sent then
        talk('/pilot heal')
        stepData.sent = true
    elseif now() - stepT > 1 then
        nextStep()
    end
end

function handlers.say()
    if not stepData.sent then
        talk(step.text)
        stepData.sent = true
    elseif now() - stepT > 1.5 then
        nextStep()
    end
end

-- (f2_stable proof, 2026-12-23: Ropemaker Iwan, pacing a tile round his spot behind the counter, let every "hi" go
-- unanswered; on a test copy a failed "hi" reached no NPC script at all, so the engine dropped it, it seems, while he
-- stood a step too far) greet an NPC as a player does: wait until it is within reach, then speak:
-- { "do": "greet", "npc": "Ropemaker Iwan", "text": "hi", "within": 2, "timeout": 20 }
function handlers.greet(player)
    local me = player:getPosition()
    local npc
    for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
        if c:isNpc() and c:getName() == step.npc then npc = c end
    end
    local d = npc and npc:getPosition().z == me.z and dist(me, npc:getPosition()) or nil
    if not stepData.sent and ((d and d <= (step.within or 2)) or now() - stepT > (step.timeout or 20)) then
        talk(step.text or 'hi')
        stepData.sent, stepData.sentAt = true, now()
        log('greet: "' .. (step.text or 'hi') .. '" to ' .. tostring(step.npc) .. ' ' .. (d and (d .. ' tiles off')
            or 'not in sight') .. (now() - stepT > 0.5 and (' after waiting ' .. math.floor(now() - stepT) .. ' s') or ''))
    elseif stepData.sent and now() - stepData.sentAt > 1.5 then
        nextStep()
    end
end

-- (mount checks) press the mount key as a player does (Ctrl+R): up if down, down if up; the log says which
function handlers.mountkey()
    local me = g_game.getLocalPlayer()
    if not stepData.sent then
        log('mountkey: mounted before = ' .. tostring(me:isMounted()))
        g_game.mount(not me:isMounted())
        stepData.sent = true
    elseif now() - stepT > 2 then
        log('mountkey: mounted after = ' .. tostring(me:isMounted()))
        nextStep()
    end
end

-- (mount checks) choose a mount the way the outfit window does when it is closed with OK: the same request to the
-- server, the current outfit with this mount's look ("look": the mount's client look number)
function handlers.pickmount()
    local me = g_game.getLocalPlayer()
    if not stepData.sent then
        local o = me:getOutfit()
        o.mount = step.look
        log('pickmount: asking for mount look ' .. tostring(step.look) .. ', mounted before = ' .. tostring(me:isMounted()))
        g_game.changeOutfit(o)
        stepData.sent = true
    elseif now() - stepT > 2 then
        log('pickmount: mounted after = ' .. tostring(me:isMounted()) .. ', mount look now = ' .. tostring(me:getOutfit().mount))
        nextStep()
    end
end

-- talk to an NPC after "hi": Canary's NPCs only listen to the NPCs channel once a conversation has started
function handlers.npc()
    if not stepData.sent then
        -- NPCs only listen within 3 tiles and some wander: wait (up to 15 s) until the nearest NPC is in earshot
        local me = g_game.getLocalPlayer():getPosition()
        local best
        for _, c in ipairs(g_map.getSpectators(me, false)) do
            if c:isNpc() then
                local p = c:getPosition()
                local d = math.max(math.abs(p.x - me.x), math.abs(p.y - me.y))
                if not best or d < best then best = d end
            end
        end
        if best and best > 3 and now() - stepT < 15 then return end
        if best and best > 3 then log('npc: nearest NPC is ' .. best .. ' tiles away; talking anyway') end
        g_game.talkChannel(MessageModes.NpcTo, 0, step.text)
        stepData.sent = now()
    elseif now() - stepData.sent > 1.5 then
        nextStep()
    end
end

-- use what lies on a map tile (open a chest): { "do": "use", "at": [x, y, z] }
function handlers.use()
    if not stepData.sent then
        local p = toPos(step.at)
        local tile = g_map.getTile(p)
        local thing = tile and tile:getTopUseThing()
        if thing then
            g_game.use(thing)
            log('use: ' .. fmtPos(p))
        else
            log('use: nothing to use at ' .. fmtPos(p))
        end
        stepData.sent = now()
    elseif now() - stepData.sent > 2 then
        nextStep()
    end
end

-- wear an item from the backpack: { "do": "equip", "id": 3350, "slot": "left" } (left right ammo body head legs feet)
function handlers.equip(player)
    if stepData.done then
        if now() - stepT > 1.5 then nextStep() end
        return
    end
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            if it:getId() == step.id then
                local slots = { left = InventorySlotLeft, right = InventorySlotRight, ammo = InventorySlotAmmo,
                    body = InventorySlotBody, head = InventorySlotHead, legs = InventorySlotLeg, feet = InventorySlotFeet }
                local slot = slots[step.slot or 'left'] or InventorySlotLeft
                g_game.move(it, { x = 65535, y = slot, z = 0 }, it:getCount())
                log('equip: moved item ' .. step.id .. ' to the ' .. (step.slot or 'left') .. ' hand')
                stepData.done = true
                return
            end
        end
    end
    if not stepData.opened then
        openBackpack(player)
        stepData.opened = true
    elseif now() - stepT > 4 then
        log('equip: item ' .. step.id .. ' not found')
        nextStep()
    end
end

function handlers.cast(player)
    if not stepData.sent then
        if step.target then
            local list = step.target == 'player' and players(player) or monsters(player)
            if step.target == 'player' then g_game.setSafeFight(false) end -- secure mode off, like a player who means it
            if list[1] then
                g_game.setChaseMode(DontChase)
                if g_game.getAttackingCreature() ~= list[1].c then g_game.attack(list[1].c) end
            else
                log('cast: no monster to target')
            end
        end
        if step.dir then -- face a fixed way first: "north", "east", "south", "west"
            g_game.turn(({ north = North, east = East, south = South, west = West })[step.dir])
        end
        if step.face then -- "target": turn toward the nearest monster (waves, beams); "away": turn away (dashes)
            local list = step.target == 'player' and players(player) or monsters(player)
            if list[1] then
                local a, b = player:getPosition(), list[1].c:getPosition()
                local dx, dy = b.x - a.x, b.y - a.y
                if step.face == 'away' then dx, dy = -dx, -dy end
                local dir
                if math.abs(dx) > math.abs(dy) then dir = dx > 0 and East or West else dir = dy > 0 and South or North end
                g_game.turn(dir)
            end
        end
        stepData.sent, stepData.shot = now(), 1
        talk(step.text)
        return
    end
    local shots = step.shots or {}
    local due = shots[stepData.shot]
    if due and now() - stepData.sent >= due then
        local name = 'autopilot_' .. (step.name or idx) .. '_' .. stepData.shot .. '.png'
        g_app.doScreenshot(name)
        log('screenshot ' .. name)
        stepData.shot = stepData.shot + 1
    elseif not due and now() - stepData.sent >= (step.gap or 2.2) then
        nextStep()
    end
end

-- (PL5 check, 2026-12-24) one step in a direction with screenshots part way through it, to see a look's walk frames in
-- the real client: { "do": "stepshot", "dir": "east", "name": "w", "shots": [0.05, 0.15, 0.3], "gap": 1.5 }
function handlers.stepshot(player)
    if not stepData.sent then
        g_game.walk(({ north = North, east = East, south = South, west = West })[step.dir or 'east'])
        stepData.sent, stepData.shot = now(), 1
        return
    end
    local due = (step.shots or {})[stepData.shot]
    if due and now() - stepData.sent >= due then
        g_app.doScreenshot('autopilot_' .. (step.name or idx) .. '_' .. stepData.shot .. '.png')
        stepData.shot = stepData.shot + 1
    elseif not due and now() - stepData.sent >= (step.gap or 1.5) then
        nextStep()
    end
end

-- (PvP tests) use a rune from the backpack on the tile `ahead` tiles in front of you
function handlers.rune(player)
    if not stepData.sent then
        local pos = player:getPosition()
        local d = player:getDirection()
        local dx = (d == East and 1) or (d == West and -1) or 0
        local dy = (d == South and 1) or (d == North and -1) or 0
        local to = { x = pos.x + dx * (step.ahead or 2), y = pos.y + dy * (step.ahead or 2), z = pos.z }
        local tile = g_map.getTile(to)
        local thing = tile and tile:getTopUseThing()
        if thing then
            g_game.useInventoryItemWith(step.id, thing)
            log('rune ' .. step.id .. ' used at ' .. fmtPos(to))
        else
            log('rune: no tile at ' .. fmtPos(to))
        end
        stepData.sent = now()
    elseif now() - stepData.sent > (step.gap or 2) then
        nextStep()
    end
end

-- (AD5 tests) use an item in an open backpack, as a player double-clicks it: read a treasure map
-- { "do": "useitem", "id": 5706 }   ("on": [x, y, z] uses it on the thing at that tile, e.g. a wreath on a grave)
-- a right-click on an item in the backpack, decided as the client's own interface decides it (game_interface: an item
-- the client marks "use with" starts the crosshairs, any other is used on the spot): { "do": "rightclick", "id": 3031 }
-- (Jay, 2026-12-09: right-clicking a gold stack gave crosshairs instead of changing it to platinum)
function handlers.rightclick(player)
    if not stepData.sent then
        local done, it = false, nil
        for _, c in pairs(g_game.getContainers()) do         -- the biggest stack, as a player clicks the full one
            for _, x in ipairs(c:getItems()) do
                if x:getId() == step.id and (not it or x:getCount() > it:getCount()) then it = x end
            end
        end
        for _ = 1, 1 do
            do
                if it then
                    done = true
                    if it:isMultiUse() then
                        log('rightclick: crosshairs (the client treats item ' .. step.id .. ' as use-with)')
                        remember('rightclick: crosshairs')
                    elseif step.selfuse then -- (test: the coin used with itself, the server's use-with path)
                        g_game.useWith(it, it)
                        log('rightclick: used item ' .. step.id .. ' with itself')
                        remember('rightclick: used with itself')
                    else
                        g_game.use(it)
                        log('rightclick: used item ' .. step.id .. ' on the spot')
                        remember('rightclick: used on the spot')
                    end
                end
            end
        end
        if not done then log('rightclick: no item ' .. step.id .. ' in an open container') end
        stepData.sent = now()
    elseif now() - stepData.sent > (step.gap or 2) then
        nextStep()
    end
end

function handlers.useitem(player)
    if not stepData.sent then
        local done = false
        for _, c in pairs(g_game.getContainers()) do
            for _, it in ipairs(c:getItems()) do
                if not done and it:getId() == step.id then
                    local tile = step.on and g_map.getTile(toPos(step.on))
                    local target = tile and tile:getTopUseThing()
                    if target then g_game.useWith(it, target) else g_game.use(it) end -- FD1b: "on": use it on a tile's thing
                    done = true
                end
            end
        end
        log(done and ('used item ' .. step.id) or ('useitem: no item ' .. step.id .. ' in an open container'))
        stepData.sent = now()
    elseif now() - stepData.sent > (step.gap or 2) then
        nextStep()
    end
end

-- (guided test, NR19) put goods from the depot up for sale in the open market window, as its Create Offer button does:
-- { "do": "marketsell", "id": 3447, "count": 10, "price": 5 }
function handlers.marketsell()
    if not stepData.sent then
        g_game.createMarketOffer(1, step.id, 0, step.count or 1, step.price or 1, 0)
        log('market: offered ' .. (step.count or 1) .. ' of item ' .. step.id .. ' at ' .. (step.price or 1))
        stepData.sent = now()
    elseif now() - stepData.sent > 2 then
        nextStep()
    end
end

-- drag goods from the backpack onto a thing in an open container (the depot chest in the open locker), as a player does:
-- { "do": "stow", "id": 3277, "into": 3502 }; it says what the open containers hold when that thing is not there
function handlers.stow(player)
    local function look()
        local from, into, seen = nil, nil, {}
        for k, c in pairs(g_game.getContainers()) do
            seen[#seen + 1] = '[window ' .. k .. ' ' .. c:getName() .. ']'
            for _, it in ipairs(c:getItems()) do
                if it:getId() == step.id then from = from or it end
                if it:getId() == step.into then into = into or it end
            end
        end
        return from, into, table.concat(seen, ' ')
    end
    if not stepData.t then stepData.t = now() end
    if stepData.sent then
        if now() - stepData.sent > 2 then nextStep() end
        return
    end
    local from, into, seen = look()
    if from and into then
        g_game.move(from, into:getPosition(), from:getCount())
        log('stow: put away; open: ' .. seen)
        remember('stow: put away')
        stepData.sent = now()
    elseif now() - stepData.t > 14 then
        log('stow: not possible; open: ' .. seen)
        remember('stow: not possible; open: ' .. seen)
        stepData.sent = now()
    elseif now() - (stepData.asked or 0) > 2 then
        stepData.asked = now()
        log('stow: ' .. (from and 'has it' or 'has it not') .. ', ' .. (into and 'box' or 'no box') .. '; open: ' .. seen)
        if not from then
            -- the testers' small game window has no room for depot and backpack: the client shut one to show the other
            for _, c in pairs(g_game.getContainers()) do
                if c.window then c.window.close = function() end end
            end
            openBackpack(player)
        elseif step.inside then                      -- the box is in the depot chest, the chest in the open locker
            for _, c in pairs(g_game.getContainers()) do
                if c.window then c.window.close = function() end end
                for _, it in ipairs(c:getItems()) do
                    if it:getId() == step.inside then g_game.use(it) return end
                end
            end
        end
    end
end

-- buy from the first sell offer of an item in the open market window: { "do": "marketbuy", "id": 3277, "count": 2 }
function handlers.marketbuy()
    if not stepData.sent then
        stepData.sent = now()
        stepData.onOffer = function(action, amount, counter, itemId, _, price, _, timestamp)
            if action == 1 and itemId == step.id and not stepData.accepted then
                stepData.accepted = true
                remember('market: ' .. amount .. ' on sale at ' .. price)
                g_game.acceptMarketOffer(timestamp, counter, math.min(step.count or 1, amount))
            end
        end
        connect(g_game, { onMarketReadOffer = stepData.onOffer })
        g_game.browseMarket(3, step.id, 0)
    elseif now() - stepData.sent > 4 then
        disconnect(g_game, { onMarketReadOffer = stepData.onOffer })
        if not stepData.accepted then remember('market: nothing on sale') end
        nextStep()
    end
end

-- (AD1 tests) look at a creature on screen, as a player shift-clicks it: { "do": "look", "name": "Pilot Bo" }
function handlers.look(player)
    if not stepData.sent then
        local found = nil
        for _, c in ipairs(g_map.getSpectators(player:getPosition(), false) or {}) do
            if not found and c:getName() == step.name then
                found = c
            end
        end
        if found then
            g_game.look(found)
            log('looked at ' .. step.name)
        else
            log('look: no ' .. tostring(step.name) .. ' on screen')
        end
        stepData.sent = now()
    elseif now() - stepData.sent > (step.gap or 2) then
        nextStep()
    end
end

-- use the thing on top of a tile next to you ("at": [x, y, z]): read a stone, pull a lever, open a chest
function handlers.use(player)
    if not stepData.sent then
        if modules.game_textwindow and modules.game_textwindow.destroyWindows then
            modules.game_textwindow.destroyWindows() -- a stone's text from the last use would sit on top
        end
        local to = { x = step.at[1], y = step.at[2], z = step.at[3] }
        local tile = g_map.getTile(to)
        local thing = tile and tile:getTopUseThing()
        -- "want": the id meant; a body that fell on it is dragged to your own feet first (a dead snapper on Brother
        -- Tam's grave, 2026-12-28), as a player does
        if thing and step.want and thing:getId() ~= step.want and (stepData.moved or 0) < 8 then
            if not stepData.movedAt or now() - stepData.movedAt > 1 then
                stepData.moved, stepData.movedAt = (stepData.moved or 0) + 1, now()
                g_game.move(thing, player:getPosition(), 1)
                log('dragged ' .. thing:getId() .. ' off ' .. fmtPos(to))
            end
            return
        end
        if thing and step.click then
            -- as a player's left click, through the client's own click rules (the ground chests: Jay, 2026-12-28)
            modules.game_interface.processMouseAction({ x = 0, y = 0 }, MouseLeftButton, to, thing, thing, nil, nil)
            log('clicked ' .. thing:getId() .. ' at ' .. fmtPos(to))
        elseif thing then
            g_game.use(thing)
            log('used ' .. thing:getId() .. ' at ' .. fmtPos(to))
        else
            log('use: nothing at ' .. fmtPos(to))
        end
        stepData.sent = now()
    elseif now() - stepData.sent > (step.gap or 2) then
        nextStep()
    end
end

-- (PvP tests) for `seconds`, say `text` the moment you are held (paralysed or rooted): how a player counters a root
function handlers.react(player)
    stepData.last = stepData.last or 0
    if PlayerStates and bit.band(player:getStates(), PlayerStates.Paralyze) > 0 and now() - stepData.last > 2.2 then
        talk(step.text)
        stepData.last = now()
        log('held: said ' .. step.text)
    end
    if now() - stepT >= (step.seconds or 30) then nextStep() end
end

-- look at the item in a slot ("slot": "left", "right", "head", ...), as a player's Look does; the server's
-- "You see ..." line arrives as a message and is logged
function handlers.lookitem(player)
    if not stepData.sent then
        local slots = { head = InventorySlotHead, neck = InventorySlotNeck, body = InventorySlotBody, right = InventorySlotRight,
            left = InventorySlotLeft, legs = InventorySlotLeg, feet = InventorySlotFeet, finger = InventorySlotFinger }
        local it = player:getInventoryItem(slots[step.slot or 'left'] or InventorySlotLeft)
        if it then g_game.look(it) else log('lookitem: nothing in ' .. tostring(step.slot)) end
        stepData.sent = now()
    elseif now() - stepData.sent > 1.5 then
        nextStep()
    end
end

-- open the Journal, press one of its tab buttons ("tab": the button's text, e.g. "Discoveries") as a click does,
-- log what the tab shows, screenshot it, close the Journal
function handlers.journaltab(player)
    local ui = rawget(_G, 'SpireJournalUi') or (modules.game_spirebound and modules.game_spirebound.SpireJournalUi)
    if not stepData.opened then
        if ui and ui.toggle then ui.toggle() end
        stepData.opened = now()
        return
    end
    local win = g_ui.getRootWidget():recursiveGetChildById('tabs')
    win = win and win:getParent()
    if not stepData.clicked and now() - stepData.opened > 1 then
        local tabs = win and win:getChildById('tabs')
        for _, b in ipairs(tabs and tabs:getChildren() or {}) do
            if b:getText() == (step.tab or 'Discoveries') and b.onClick then b.onClick(b) end
        end
        stepData.clicked = now()
        log('journaltab: pressed ' .. tostring(step.tab or 'Discoveries') .. (win and '' or ' (no Journal window)'))
    elseif stepData.clicked and not stepData.shot and now() - stepData.clicked > 2 then
        log('journaltab: title ' .. tostring(win and win:getText()))
        local body = win and win:getChildById('body')
        for i, l in ipairs(body and body:getChildren() or {}) do
            if i <= 12 then log('journaltab: ' .. tostring(l:getText())) end
            if i <= 40 then remember('journal: ' .. tostring(l:getText())) end -- HL13: the head reads the Quests tab
        end
        g_app.doScreenshot('autopilot_' .. (step.name or 'journal') .. '.png')
        stepData.shot = now()
    elseif stepData.shot and now() - stepData.shot > 1 then
        if ui and ui.hide then ui.hide() end
        nextStep()
    end
end

-- HL13: answer the last window with choices as a player clicks one and presses its first button ("Go"):
-- { "do": "modal", "choice": "town", "button": "Go", "timeout": 6 }; the choice is matched by its words (case ignored)
function handlers.modal(player)
    stepData.t0 = stepData.t0 or now()
    if not lastModal then
        if now() - stepData.t0 > (step.timeout or 6) then log('modal: no window came'); remember('dialog: none came'); nextStep() end
        return
    end
    local want = (step.choice or ''):lower()
    local choice = nil
    for _, c in ipairs(lastModal.choices) do
        if not choice and (want == '' or tostring(c[2]):lower():find(want, 1, true)) then choice = c end
    end
    if not choice and #lastModal.choices == 0 then choice = { 0xFF, '' } end -- a window with buttons only (the Company Board's Hire)
    local button = lastModal.buttons[1]
    for _, b in ipairs(lastModal.buttons) do
        if step.button and tostring(b[2]):lower() == step.button:lower() then button = b end
    end
    if choice and button then
        g_game.answerModalDialog(lastModal.id, button[1], choice[1])
        log('modal: chose "' .. tostring(choice[2]) .. '" with "' .. tostring(button[2]) .. '"')
        remember('dialog: chose ' .. tostring(choice[2]))
    else
        log('modal: no choice like "' .. want .. '" in "' .. lastModal.title .. '"')
        remember('dialog: no choice like ' .. want)
    end
    local cm = rawget(_G, 'controllerModal')
    if cm and cm.ui then pcall(function() cm:unloadHtml() end) end
    lastModal = nil
    nextStep()
end

-- open the spellbook window, log what it lists, screenshot it, close it
function handlers.spellbook()
    local m = modules.game_spelllist
    if not stepData.sent then
        if m and m.toggle then m.toggle() end
        stepData.sent = now()
    elseif step.myclass and not stepData.filtered and now() - stepData.sent > 0.8 then
        -- NF4: tick the list's "Vocation" button (hide other classes' spells), as a player would
        local w = m and m.spelllistWindow
        local b = w and w:getChildById('buttonFilterVocation')
        if b and m.toggleFilter then m.toggleFilter(b) end
        stepData.filtered = true
    elseif now() - stepData.sent > 1.5 and not stepData.shot then
        local list, shown = m and m.spellList, {}
        for _, child in ipairs(list and list:getChildren() or {}) do
            if child:isVisible() then table.insert(shown, child:getId()) end
        end
        log('spellbook: ' .. #shown .. ' shown: ' .. table.concat(shown, ', ', 1, math.min(#shown, 12)))
        if step.myclass then -- NF4: whose spells are they? (the server's class numbers each shown spell lists)
            local lp, owners = g_game.getLocalPlayer(), {}
            for _, id in ipairs(shown) do
                local info = SpellInfo and SpellInfo[m.SpelllistProfile or 'Default'] and SpellInfo[m.SpelllistProfile or 'Default'][id]
                for _, v in ipairs(info and info.vocations or {}) do owners[v] = (owners[v] or 0) + 1 end
            end
            local parts = {}
            for v, n in pairs(owners) do parts[#parts + 1] = v .. '=' .. n end
            table.sort(parts)
            log('spellbook myclass: client vocation ' .. tostring(lp and lp:getVocation()) .. ', shown spells by server class ' .. table.concat(parts, ' '))
        end
        g_app.doScreenshot('autopilot_' .. (step.name or 'spellbook') .. '.png')
        stepData.shot = now()
    elseif stepData.shot and now() - stepData.shot > 1 then
        if m and m.toggle then m.toggle() end
        nextStep()
    end
end

-- write down where every monster in view stands, every 2 seconds (S5: does a pack keep together round its leader?)
-- { "do": "watch", "seconds": 30 }
function handlers.watch(player)
    if not stepData.last or now() - stepData.last >= 2 then
        stepData.last = now()
        local pos, parts = player:getPosition(), {}
        for _, m in ipairs(monsters(player)) do
            local p = m.c:getPosition()
            parts[#parts + 1] = string.format('%s (%+d,%+d)', m.c:getName(), p.x - pos.x, p.y - pos.y)
        end
        log('watch: ' .. (#parts > 0 and table.concat(parts, ', ') or 'no monsters in view'))
    end
    if now() - stepT >= (step.seconds or 10) then nextStep() end
end

-- (night run) after the end: keep fighting back where it stands while finish() waits for the logout to be allowed
-- (raid session, 2026-12-23: two Ruin Archers shot a stopped Ranger from 4 tiles for two minutes; it only healed and drank
-- and died, the logout refused all the while) it fights whatever is in reach of a bow or a spell, not only what is next
-- to it, so the fight that keeps it from logging out can end
function handlers.outlast(player)
    fight(player, 7)
end

function handlers.wait()
    if now() - stepT >= (step.seconds or 1) then nextStep() end
end

-- write down what is worn in every slot and what the backpack holds: { "do": "inventory" }
-- (Grok session 3: a new Ranger had no arrows; the check must see the real equipment, not a test kit)
function handlers.inventory(player)
    if not stepData.opened then
        openBackpack(player)
        local rh = player:getInventoryItem(InventorySlotRight) -- NF5: a worn quiver's contents too
        local rhOpen = false
        for _, c in pairs(g_game.getContainers()) do
            local ci = c:getContainerItem()
            if rh and ci and ci:getId() == rh:getId() then rhOpen = true end
        end
        if rh and rh:isContainer() and not rhOpen then g_game.open(rh, nil) end -- (an open quiver would shut too)
        stepData.opened = true
        return
    end
    if now() - stepT < 1.5 then return end
    local names = { [InventorySlotHead] = 'head', [InventorySlotNeck] = 'neck', [InventorySlotBack] = 'back',
        [InventorySlotBody] = 'body', [InventorySlotRight] = 'right hand', [InventorySlotLeft] = 'left hand',
        [InventorySlotLeg] = 'legs', [InventorySlotFeet] = 'feet', [InventorySlotFinger] = 'finger', [InventorySlotAmmo] = 'ammo' }
    for slot = InventorySlotHead, InventorySlotAmmo do
        local it = player:getInventoryItem(slot)
        log(string.format('inventory: %s = %s', names[slot] or slot, it and (it:getId() .. ' x' .. it:getCount()) or 'empty'))
    end
    for _, c in pairs(g_game.getContainers()) do
        local ids = {}
        for _, it in ipairs(c:getItems()) do ids[#ids + 1] = it:getId() .. ' x' .. it:getCount() end
        log('inventory: container ' .. (c:getName() or '?') .. ' holds ' .. table.concat(ids, ', '))
    end
    nextStep()
end

-- S4: form a party the way players do (the right-click menu's invite / join / share experience):
--   leader:  { "do": "party", "invite": ["Pilot Ranger", "Pilot Mystic"], "share": true, "seconds": 40 }
--   member:  { "do": "party", "join": "Pilot Vanguard", "seconds": 40 }
-- Retries every 2 seconds until done or out of time; logs who is in the party (the shields over their heads).
local function namedInSight(player, name)
    for _, e in ipairs(players(player)) do
        if e.c:getName() == name then return e.c end
    end
    return nil
end

function handlers.party(player)
    local s = step
    if now() - (stepData.last or 0) < 2 then return end
    stepData.last = now()
    local done = true
    if s.invite then
        for _, name in ipairs(s.invite) do
            local c = namedInSight(player, name)
            local shield = c and c:getShield() or 0
            stepData.joined = stepData.joined or {}
            if c and (shield == ShieldBlue or shield == ShieldBlueSharedExp or shield == ShieldBlueNoSharedExpBlink
                    or shield == ShieldBlueNoSharedExp) then
                stepData.joined[name] = true -- once joined, a member may walk out of sight (S4: they head into the cave)
            end
            if stepData.joined[name] then
                -- already in the party
            elseif not c or (shield ~= ShieldBlue and shield ~= ShieldBlueSharedExp and shield ~= ShieldBlueNoSharedExpBlink
                    and shield ~= ShieldBlueNoSharedExp) then
                done = false
                if c and shield ~= ShieldWhiteBlue then
                    g_game.partyInvite(c:getId())
                    log('party: invited ' .. name)
                end
            end
        end
        if done and s.share and not stepData.shared then
            g_game.partyShareExperience(true)
            stepData.shared = true
            log('party: shared experience switched on')
        end
    end
    if s.join then
        local c = namedInSight(player, s.join)
        local mine = player:getShield()
        if mine ~= ShieldBlue and mine ~= ShieldBlueSharedExp and mine ~= ShieldBlueNoSharedExpBlink and mine ~= ShieldBlueNoSharedExp then
            done = false
            if c and c:getShield() == ShieldWhiteYellow then
                g_game.partyJoin(c:getId())
                log('party: joined ' .. s.join .. "'s party")
            end
        end
    end
    local names = {}
    for _, e in ipairs(players(player)) do names[#names + 1] = e.c:getName() .. '=' .. e.c:getShield() end
    log('party: my shield ' .. player:getShield() .. '; others ' .. table.concat(names, ', '))
    if done or now() - stepT > (s.seconds or 40) then
        log(done and 'party: formed' or 'party: NOT formed in time')
        nextStep()
    end
end

-- M5: switch the built-in bot (vBot) on or off for this character: { "do": "bot", "on": true }
function handlers.bot(player)
    if not stepData.done then
        local settings = g_settings.getNode('bot') or {}
        local index = g_game.getCharacterName() .. '_' .. g_game.getClientVersion()
        settings[index] = { enabled = step.on ~= false, config = step.config or 'vBot_4.8' }
        g_settings.setNode('bot', settings)
        g_settings.save()
        stepData.done = true
        local ok, err = true, nil
        if modules.game_bot and modules.game_bot.refresh then ok, err = pcall(modules.game_bot.refresh) end
        log('bot: ' .. ((step.on ~= false) and 'on' or 'off') .. (ok and '' or (' (bot start error: ' .. tostring(err) .. ')')))
        return
    end
    if now() - stepT >= 3 then nextStep() end
end

-- M5: is a player fight on, is the bot guard installed, and what does it report? { "do": "botguard" }
function handlers.botguard(player)
    local sb = modules.game_spirebound
    log('botguard: player fight = ' .. tostring(sb and sb.pvpLocked and sb.pvpLocked()))
    local lt = g_resources.fileExists('/bot/vBot_4.8/_Loader.lua') and g_resources.readFileContents('/bot/vBot_4.8/_Loader.lua') or ''
    log('botguard: guard in the bot load order = ' .. tostring(lt:find('spirebound_pvp_guard', 1, true) ~= nil)
        .. ', bookmarks = ' .. select(2, lt:gsub('"spirebound_mark"', '')))
    local g = sb and sb.botGuard
    if g then
        log(string.format('botguard: bot running, %d of %d helper jobs guarded, %d bookmarks, fight seen by the bot = %s',
            g.paused or 0, g.jobs or 0, g.marks or 0, tostring(g.locked)))
        log(string.format('botguard: cavebot on = %s, paused job runs held back = %d, bot casts during fights = %d%s',
            tostring(g.cavebotOn), g.held or 0, g.healsInFight or 0, g.lastWords and (' (last: "' .. g.lastWords .. '")') or ''))
        log(string.format('botguard: cavebot route has %d steps, now at "%s"', g.caveSteps or 0, tostring(g.caveAt)))
    else
        log('botguard: the bot is not running (or its guard has not loaded)')
    end
    nextStep()
end

function handlers.live_wait()
    if stepData.polled and now() - stepData.polled < 0.75 then return end
    stepData.polled = now()
    if not g_resources.fileExists(CMD) then return end
    local ok, cmd = pcall(json.decode, g_resources.readFileContents(CMD))
    if not ok or type(cmd) ~= 'table' or (cmd.seq or 0) <= liveSeq then return end
    liveSeq = cmd.seq
    if cmd.stop then return finish('stopped by the tester') end
    log('live: command ' .. liveSeq .. ' with ' .. #(cmd.steps or {}) .. ' steps')
    plan.steps, idx, step = cmd.steps or {}, 0, nil
    nextStep()
end

-- (night run) close the Journal and task windows a command opened, as a player closes them: { "do": "closeui" }
function handlers.closeui()
    -- read what the window shows first, as a player reads the Upgrade tab before closing it (NR8 proof tier: the
    -- weapon's tier and the shards carried are only in the window, never in a chat line)
    local win = g_ui.getRootWidget():recursiveGetChildById('spireJournal')
    local body = win and win:recursiveGetChildById('body')
    if body then
        for _, l in ipairs(body:getChildren()) do
            local s = l.getText and l:getText() or ''
            if s ~= '' then remember('window: ' .. s); log('window: ' .. s) end
        end
    end
    local m = modules.game_spirebound
    if m then
        if m.hideJournal then pcall(m.hideJournal) end
        if m.hideTasks then pcall(m.hideTasks) end
    end
    -- the book-like text windows too (the !spells list), as a player presses Ok (first-hour play, 2026-12-23: it
    -- stayed over the middle of the screen through the Registrar and the Proving)
    local tw = modules.game_textwindow
    if tw and tw.destroyWindows then pcall(tw.destroyWindows) end
    nextStep()
end

-- SH2: the Spire Shop window, pressed as a player does.
--   { "do": "shop", "a": "open" }  { "do": "shop", "a": "cat", "cat": "mounts" }
--   { "do": "shop", "a": "preview" | "tryon" | "buy", "id": "outfit_gilded_duelist", "name": "shot name" }
--   { "do": "shop", "a": "close" }
-- Each logs "shop: ..." lines (the window's coins, categories, rows, the preview's look, what the server said, and the
-- character's own look) and takes a screenshot autopilot_<name>.png.
local function shopUi()
    return rawget(_G, 'SpireShopUi') or (modules.game_spirebound and modules.game_spirebound.SpireShopUi)
end

local function myLook()
    local p = g_game.getLocalPlayer()
    local o = p and p:getOutfit() or {}
    return string.format('look type=%s mount=%s', tostring(o.type), tostring(o.mount or 0))
end

function handlers.myoutfit()
    log('shop: me ' .. myLook())
    remember('shop me: ' .. myLook())
    nextStep()
end

function handlers.shop(player)
    local ui = shopUi()
    local a = step.a or 'open'
    if not stepData.pressed then
        if not ui then
            log('shop: no shop window in this client')
            nextStep()
            return
        end
        local ok
        if a == 'open' then
            if ui.window() then ui.hide() end
            ui.toggle()
            ok = true
        elseif a == 'close' then
            ui.hide()
            ok = true
        elseif a == 'cat' then
            ok = ui.press('cat', step.cat)
        else
            ok = ui.press(a, step.id)
        end
        log(string.format('shop: pressed %s %s%s', a, tostring(step.id or step.cat or ''), ok and '' or ' (no such button, or it is greyed out)'))
        stepData.pressed = now()
        return
    end
    if now() - stepData.pressed < (step.wait or 2) then return end
    local win = ui and ui.window()
    if win then
        log('shop: ' .. tostring(win:getChildById('coins'):getText()))
        for _, b in ipairs(win:getChildById('cats'):getChildren()) do
            log('shop: category ' .. tostring(b:getText()))
        end
        local n = 0
        for _, r in ipairs(win:getChildById('list'):getChildren()) do
            n = n + 1
            if n <= 6 then
                log(string.format('shop: row %s | %s | %s', tostring(r:getChildById('name'):getText()),
                    tostring(r:getChildById('price'):getText()), tostring(r:getChildById('label'):getText())))
            end
        end
        log('shop: rows ' .. n)
        local box = win:getChildById('previewBox')
        local look = box:getChildById('previewLook')
        local o
        pcall(function() o = look and look:isVisible() and look:getCreature():getOutfit() or nil end)
        log(string.format('shop: preview %s, look type=%s mount=%s', tostring(box:getChildById('previewTitle'):getText()),
            tostring(o and o.type), tostring(o and (o.mount or 0))))
        log('shop: said ' .. tostring(win:getChildById('said'):getText()))
        remember('shop said: ' .. tostring(win:getChildById('said'):getText()))
    else
        log('shop: the window is closed')
    end
    log('shop: me ' .. myLook())
    remember('shop me: ' .. myLook())
    if a ~= 'close' then
        g_app.doScreenshot('autopilot_' .. (step.name or ('shop_' .. a)) .. '.png')
    end
    nextStep()
end

-- SH8: a Spire token from the Store Inbox (the purse slot) into the backpack, so it can be handed over or used:
--   { "do": "inboxtobag", "id": 6498 }
function handlers.inboxtobag(player)
    if not stepData.opened then
        local inbox = player:getInventoryItem(InventorySlotPurse)
        if inbox then g_game.open(inbox, nil) end
        stepData.opened = now()
        log('inboxtobag: ' .. (inbox and 'opened the Store Inbox' or 'no Store Inbox'))
        return
    end
    if not stepData.moved and now() - stepData.opened > 1.5 then
        for _, c in pairs(g_game.getContainers()) do
            for _, it in ipairs(c:getItems()) do
                if not stepData.moved and it:getId() == (step.id or 6498) then
                    g_game.move(it, { x = 65535, y = InventorySlotBack, z = 0 }, 1)
                    stepData.moved = now()
                end
            end
        end
        log(stepData.moved and 'inboxtobag: moved one to the backpack' or 'inboxtobag: none in the Store Inbox')
        stepData.moved = stepData.moved or now()
        return
    end
    if stepData.moved and now() - stepData.moved > 1.5 then nextStep() end
end

-- SH8: the trade window between two testers, as players use it.
--   { "do": "tradeoffer", "id": 6498, "to": "Name" }     offer that item (from an open container) to that character
--   { "do": "tradeaccept", "offer": 3031, "with": "Name", "timeout": 25 }
--        wait for the other's offer; put an item of your own on the table if "offer" is given (the taker's side);
--        accept once both sides are on the table; done when the window closes
local tradeSeen = { own = false, counter = false, closed = false }
local tradeHooked = false
local function hookTrade()
    if tradeHooked then return end
    tradeHooked = true
    connect(g_game, {
        onOwnTrade = function() tradeSeen.own = true end,
        onCounterTrade = function() tradeSeen.counter = true end,
        onCloseTrade = function() tradeSeen.closed = true end,
    })
end

local function bagItem(id)
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            if it:getId() == id then return it end
        end
    end
end

local function playerNamed(player, name)
    for _, c in ipairs(g_map.getSpectators(player:getPosition(), false)) do
        if c:isPlayer() and c:getName() == name then return c end
    end
end

function handlers.tradeoffer(player)
    hookTrade()
    if not stepData.sent then
        tradeSeen.own, tradeSeen.counter, tradeSeen.closed = false, false, false
        local it, who = bagItem(step.id or 6498), playerNamed(player, step.to or '')
        if it and who then g_game.requestTrade(it, who) end
        log(string.format('tradeoffer: %s to %s', it and 'offered' or 'no such item', who and who:getName() or ('nobody called ' .. tostring(step.to))))
        stepData.sent = now()
    elseif now() - stepData.sent > 1.5 then
        nextStep()
    end
end

function handlers.tradeaccept(player)
    hookTrade()
    stepData.t0 = stepData.t0 or now()
    if now() - stepData.t0 > (step.timeout or 25) then
        log('tradeaccept: timed out (own ' .. tostring(tradeSeen.own) .. ', theirs ' .. tostring(tradeSeen.counter) .. ')')
        pcall(g_game.rejectTrade)
        nextStep()
        return
    end
    if step.offer and tradeSeen.counter and not tradeSeen.own and not stepData.offered then
        local it, who = bagItem(step.offer), playerNamed(player, step.with or '')
        if it and who then g_game.requestTrade(it, who) end
        stepData.offered = true
        log('tradeaccept: put ' .. tostring(step.offer) .. ' on the table' .. (it and '' or ' (none in the bag)'))
        return
    end
    if tradeSeen.own and tradeSeen.counter and not stepData.accepted then
        g_game.acceptTrade()
        stepData.accepted = now()
        log('tradeaccept: accepted')
        return
    end
    if stepData.accepted and (tradeSeen.closed or now() - stepData.accepted > 4) then
        log('tradeaccept: the trade window closed')
        tradeSeen.own, tradeSeen.counter, tradeSeen.closed = false, false, false
        nextStep()
    end
end

function handlers.shot()
    local name = 'autopilot_' .. (step.name or idx) .. '.png'
    g_app.doScreenshot(name)
    log('screenshot ' .. name)
    nextStep()
end

local potionsLeft -- health and mana potions in the bag (set below, where the potion lists stand)
function handlers.hunt(player)
    if plan.fair then
        local hp = player:getHealth() / math.max(1, player:getMaxHealth())
        local list, adj = monsters(player), 0
        for _, m in ipairs(list) do if m.d <= 1 then adj = adj + 1 end end
        -- (the lead, 2026-12-22, after the level 28 band run: 23 of 24 deaths with no potion left) out of potions, a
        -- player leaves the hunt, with a few kept for the walk back: { "leaveBelow": { "health": 3 } } (casters: "mana").
        -- Once nothing is next to it, the rest of this command's steps are dropped and the head sends it to town.
        local lb = step.leaveBelow
        -- (full run 2026-12-24: 79 caster deaths, most with 3 to 5 monsters next to it and its potions gone: the rule
        -- below waited for nothing to be next to it, which never came) out of potions with monsters on it, a player
        -- breaks off and walks back toward the gate; once nothing is next to it the hunt ends as below
        if lb and adj > 0 and step.home then
            local h, m = potionsLeft()
            -- (climb of 26 December: walking home through a pack without a blow back was 42 deaths; Jay, 2026-12-26: "the
            -- bot can stop the hunt instead of dying") what stands next to it is fought off while it is above half health
            -- and not crowded; it walks off only when that goes badly, and leaves as soon as nothing is next to it
            local holding = hp >= 0.5 and adj <= NightHands.hold(player:getVocation())
            if holding and ((lb.health and h < lb.health) or (lb.mana and m < lb.mana)) then
                stepData.idleSince = nil
                fight(player, 1)
                return
            elseif (lb.health and h < lb.health) or (lb.mana and m < lb.mana) then
                -- (four-hour test, 2026-12-26: a Mystic boxed in by eight Field Rats stood 20 minutes without a blow,
                -- every step home refused) three seconds on one spot is boxed in: it fights what stands next to it and
                -- tries the way home again every 8 seconds
                local spot = fmtPos(player:getPosition())
                if stepData.pinSpot ~= spot then stepData.pinSpot, stepData.pinAt = spot, now() end
                local pinned = now() - stepData.pinAt > 3
                if pinned and now() - (stepData.retreatAt or 0) <= 8 then
                    if not stepData.pinLogged then
                        stepData.pinLogged = true
                        log(string.format('hunt: boxed in by %d on the way home: fighting out', adj))
                    end
                    fight(player, 1)
                    return
                end
                if now() - (stepData.retreatAt or 0) > 1.5 then
                    stepData.retreatAt = now()
                    if g_game.isAttacking() then g_game.cancelAttack() end
                    pcall(function() g_game.cancelFollow() end)
                    g_game.setChaseMode(DontChase)
                    player:autoWalk({ x = step.home[1], y = step.home[2], z = step.home[3] })
                    if not stepData.retreatLogged then
                        stepData.retreatLogged = true
                        log(string.format('hunt: potions nearly gone (%d health, %d mana) with %d next to it: walking back toward the gate', h, m, adj))
                    end
                end
                return
            end
        end
        if lb and adj == 0 then
            local h, m = potionsLeft()
            if (lb.health and h < lb.health) or (lb.mana and m < lb.mana) then
                log(string.format('hunt: leaving, potions nearly gone (%d health, %d mana left)', h, m))
                if g_game.isAttacking() then g_game.cancelAttack() end
                idx = #plan.steps
                return nextStep()
            end
        end
        local canHeal = false
        for _, e in ipairs(kit and kit.heal or {}) do if player:getMana() >= e.mana then canHeal = true end end
        -- (Jay, 2026-12-22: "it would probably be better to let them stand and fight") it stands and fights; only a
        -- fight that is really lost (low on health with no heal and no potion left, or low with a crowd on it) ends the
        -- hunt: it walks off towards the ground's gate, the rest of this command is dropped, and the head takes it off
        -- this ground (state.fightsLost). The old rule backed off two tiles at 55% and walked back in 5 s later.
        local hpLeft = potionsLeft()
        local lost = (hp < 0.3 and not canHeal and hpLeft == 0) or (hp < 0.35 and adj > NightHands.hold(player:getVocation()))
        if lost and step.home then
            st.retreats, total.retreats = (st.retreats or 0) + 1, (total.retreats or 0) + 1
            total.fightsLost = (total.fightsLost or 0) + 1
            if g_game.isAttacking() then g_game.cancelAttack() end
            player:autoWalk(toPos(step.home))
            log(string.format('fight lost: health %d%%, %d monsters next to you, %d health potions: leaving the ground', math.floor(hp * 100), adj, hpLeft))
            remember('left a fight it had lost')
            idx = #plan.steps
            return nextStep()
        end
    end
    -- (PL2, 2026-12-24) a boss that runs: a Mystic stood still for two minutes with a fled Sunscale as its target, out
    -- of reach, while the pack killed it. With { "boss": name } a boss that has lost no health for 8 s, or is over 6
    -- tiles away for 2 s, is let go for whatever stands next to the player, and followed once nothing does.
    if step.boss then
        local me, boss, close = player:getPosition(), nil, nil
        for _, m in ipairs(monsters(player)) do
            if m.c:getName():lower() == step.boss:lower() then boss = boss or m elseif m.d <= 2 then close = close or m end
        end
        if boss then
            local pct = boss.c:getHealthPercent()
            if boss.d <= 6 or not stepData.bossFar then stepData.bossFar = now() end
            if pct ~= stepData.bossPct or g_game.getAttackingCreature() ~= boss.c then
                stepData.bossPct, stepData.bossHit = pct, now()
            end
            local away = now() - stepData.bossFar > 2
            local lost = away or now() - stepData.bossHit > 8
            local on = g_game.getAttackingCreature()
            if lost and close and on == boss.c then
                log(string.format('hunt: %s out of reach (%d tiles): fighting what is next to me', step.boss, boss.d))
                g_game.setChaseMode(DontChase)
                g_game.attack(close.c)
            elseif not close and (lost or not on) and boss.d > 3 and now() - (stepData.bossWalk or 0) > 1.5 then
                stepData.bossWalk = now()
                if on ~= boss.c then g_game.attack(boss.c) end
                g_game.setChaseMode(ChaseOpponent)
                player:autoWalk(boss.c:getPosition())
            elseif boss.d <= 3 and on == boss.c and NightHands and NightHands.VOCN[player:getVocation()] ~= 'Vanguard' then
                g_game.setChaseMode(DontChase)
            end
            stepData.bossSeen = boss.c:getPosition()
        elseif not close and stepData.bossSeen and not g_game.isAttacking() and dist(me, stepData.bossSeen) > 1
                and now() - (stepData.bossWalk or 0) > 1.5 then
            stepData.bossWalk = now()
            player:autoWalk(stepData.bossSeen)
        end
    end
    if not fight(player, step.radius or 7) and not stepData.idleSince then
        stepData.idleSince = now()
    elseif g_game.isAttacking() then
        stepData.idleSince = nil
    end
    if now() - stepT >= (step.seconds or 30) then
        if g_game.isAttacking() then g_game.cancelAttack() end
        nextStep()
    end
end

-- (party playtests) stay with the leader and fight what is near the leader:
-- { "do": "assist", "leader": "Pilot Blade", "seconds": 120, "radius": 4, "leash": 5, "ranged": true }
-- (raid Aurochs at 180,000, 2026-12-26: seven members stood at the hall's door for ten minutes, "not in sight on this
-- floor", while the tank fought 15 tiles in) the tank writes down where it is while it chases a boss, and a member that
-- has lost sight of it walks there, as a player reads it off the party's names on the minimap.
local function tankFile(name) return '/tank_at_' .. (name or ''):lower():gsub('[^a-z0-9]', '_') .. '.txt' end
local function tankAt(name)
    local f = tankFile(name)
    if not g_resources.fileExists(f) then return nil end
    local x, y, z, at = (g_resources.readFileContents(f) or ''):match('^(%d+),(%d+),(%d+),(%d+)$')
    if not at or os.time() - tonumber(at) > 10 then return nil end
    return { x = tonumber(x), y = tonumber(y), z = tonumber(z) }
end

function handlers.assist(player)
    local leader = namedInSight(player, step.leader)
    local me = player:getPosition()
    local radius, leash = step.radius or 4, step.leash or 5
    if leader and leader:getPosition().z == me.z then
        local lp = leader:getPosition()
        stepData.lastLp, stepData.lost = { x = lp.x, y = lp.y, z = lp.z }, false
        local cur = g_game.getAttackingCreature()
        local near = dist(me, lp) <= leash
        if cur and cur:getHealthPercent() > 0 and near and dist(cur:getPosition(), lp) <= radius + 2 then
            -- keep fighting this one
        else
            local best, bd
            -- (Jay, 2026-12-22, party rules) nobody pulls before the tank has the boss: the boss is attacked only once the
            -- tank has been heard casting Rally Cry next to it (the lead's rule f), or has stood next to it for 6 seconds
            -- (a tank without the spell)
            for _, m in ipairs(monsters(player)) do
                if step.boss and m.c:getName():lower() == step.boss:lower() and not stepData.tankHas then
                    -- (raid Aurochs, 2026-12-23: 26 taunts never counted with the boss 2 off) within the taunt's reach:
                    -- Challenge (2026-12-24) holds the 3x3 round the tank, and the tank now stands next to the boss
                    if dist(m.c:getPosition(), lp) <= 1 then
                        stepData.tankNear = stepData.tankNear or now()
                        local rallied = (rallyHeard[step.leader] or 0) >= stepT
                        if rallied or now() - stepData.tankNear >= 6 then
                            stepData.tankHas = true
                            log('assist: the tank has ' .. step.boss .. (rallied and ' (Rally Cry heard)' or ''))
                        end
                    else
                        stepData.tankNear = nil
                    end
                end
                local d = dist(m.c:getPosition(), lp)
                local mine = not (step.boss and m.c:getName():lower() == step.boss:lower() and not stepData.tankHas)
                if mine and d <= radius and (not bd or d < bd) then best, bd = m.c, d end
            end
            if best and near then
                g_game.setChaseMode(step.ranged and DontChase or ChaseOpponent)
                g_game.attack(best)
            else
                -- (raid Horn Brute, 2026-12-23: the Ranger had the boss in sight 86 times in 121 and attacked twice) why not
                local ms = monsters(player)
                if #ms > 0 and now() - (stepData.whyAt or 0) > 5 then
                    stepData.whyAt = now()
                    local held = step.boss and not stepData.tankHas and ' (the boss is left to the tank until it has it)' or ''
                    log('assist: not attacking with ' .. #ms .. ' in sight' .. held .. ': ' .. (near and 'none within ' .. radius ..
                        ' of the leader (nearest ' .. dist(ms[1].c:getPosition(), lp) .. ' off)' or 'more than ' .. leash ..
                        ' from the leader (' .. dist(me, lp) .. '), going to it'))
                end
                if g_game.isAttacking() then g_game.cancelAttack() end
                if dist(me, lp) > 2 and g_game.getFollowingCreature() ~= leader then g_game.follow(leader) end
            end
        end
        -- (party run 5, 2026-12-22) a ranged member keeps its distance as a real Ranger or caster does: with its target
        -- next to it, it steps back to a free tile 3 or more from the target and within the leash of the leader (the
        -- Ranger, Arcanist and Mystic followed the tank to the Axe-Lord's side and took every blow from 1 tile)
        -- (FW4 rerun, 2026-12-22) any monster next to it counts, not only the one it shoots: a healer often has no
        -- target, and the Mender stood beside the Crowned Aurochs healing until its blows killed it
        local tgt = g_game.getAttackingCreature()
        if not (tgt and tgt:getHealthPercent() > 0 and dist(me, tgt:getPosition()) <= 1) then
            for _, m in ipairs(monsters(player)) do
                if m.d <= 1 and m.c:getHealthPercent() > 0 then tgt = m.c; break end
            end
        end
        -- (2026-12-22) boxed in (no step back the path finder can walk round the monster): hold and shoot, as a
        -- player does, and look again in 3 seconds; a step back that did not move it counts the same
        if stepData.backFrom and now() - (stepData.backAt or 0) > 1.2 then
            if stepData.backFrom.x == me.x and stepData.backFrom.y == me.y then
                stepData.holdUntil = now() + 3
                log('assist: the step back did not move me: holding at ' .. fmtPos(me) .. ' for 3 s')
            end
            stepData.backFrom = nil
        end
        -- (PL2 raid, 2026-12-23) in a boss fight it steps back from the boss only and holds its ground against what the
        -- boss calls in: the Ranger backed away from the Horn Brute's calves all fight, lost the tank and hit twice
        local fromBoss = not step.boss or (tgt and tgt:getName():lower() == step.boss:lower())
        if step.ranged and fromBoss and tgt and tgt:getHealthPercent() > 0 and now() - (stepData.backAt or 0) > 1.2
                and now() >= (stepData.holdUntil or 0)
                and not player:isWalking() and dist(me, tgt:getPosition()) <= 1 then
            local cp, best, score = tgt:getPosition(), nil, nil
            for dx = -3, 3 do
                for dy = -3, 3 do
                    local to = { x = me.x + dx, y = me.y + dy, z = me.z }
                    local tile = (dx ~= 0 or dy ~= 0) and g_map.getTile(to)
                    if tile and tile:isWalkable() and not tile:getTopCreature() and dist(to, lp) <= (step.boss and math.min(leash, 4) or leash)
                            and dist(to, cp) >= 3 then
                        local n = walkSteps(me, to, 8)
                        if n then -- a way the path finder can walk, round the monster if need be; a long way round costs
                            local sc = math.min(dist(to, cp), 4) * 10 - n
                            if not score or sc > score then best, score = to, sc end
                        end
                    end
                end
            end
            if not best then
                stepData.holdUntil = now() + 3
                log('assist: boxed in next to ' .. tgt:getName() .. ' at ' .. fmtPos(me) .. ': holding and shooting for 3 s')
            end
            if best and player:autoWalk(best) then
                stepData.backFrom = { x = me.x, y = me.y }
                stepData.backAt = now()
                st.backs, total.backs = (st.backs or 0) + 1, (total.backs or 0) + 1
                log('assist: ranged, stepping back from ' .. tgt:getName() .. ' ' .. fmtPos(me) .. ' -> ' .. fmtPos(best))
            end
        end
    else
        if not stepData.lost then
            log('assist: ' .. tostring(step.leader) .. ' is not in sight on this floor')
            stepData.lost = true
        end
        -- (PL2 raid, 2026-12-23) back toward where the leader was last seen, so a member that stepped away finds it again
        local back = tankAt(step.leader) or stepData.lastLp
        if back and back.z == me.z and dist(me, back) > 2 and not player:isWalking() and now() - (stepData.backToAt or 0) > 2 then
            stepData.backToAt = now()
            if g_game.isAttacking() then g_game.cancelAttack() end
            player:autoWalk(back)
            log('assist: walking to where ' .. tostring(step.leader) .. ' is or was last seen ' .. fmtPos(back))
        else
            fight(player, radius)
        end
    end
    if now() - stepT >= (step.seconds or 60) then
        pcall(function() g_game.cancelAttackAndFollow() end)
        nextStep()
    end
end

-- (FW4, 2026-12-21) a raid's tank that follows the boss anywhere in its hall: the Crowned Aurochs' charges and its
-- "vanish" trick left the old tank (a plain hunt) without the boss in sight 78% of the time. Attack the named boss
-- whenever it is in sight on this floor, chasing it; when it is gone, walk to where it was last seen, then to the hall's
-- centre, and look again: { "do": "chase", "boss": "Crowned Aurochs", "seconds": 360, "home": [x, y, z] }
function handlers.chase(player)
    local me = player:getPosition()
    if now() - (stepData.toldAt or 0) >= 1 then
        stepData.toldAt = now()
        g_resources.writeFileContents(tankFile(g_game.getCharacterName()), me.x .. ',' .. me.y .. ',' .. me.z .. ',' .. os.time())
    end
    local boss
    for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
        if c:isMonster() and c:getName():lower() == step.boss:lower() and c:getHealthPercent() > 0 and c:getPosition().z == me.z then boss = c end
    end
    if boss then
        stepData.seen = boss:getPosition()
        stepData.seenAt = now()
        stepData.lastPct = boss:getHealthPercent()
        local cur = g_game.getAttackingCreature()
        if cur ~= boss then
            g_game.setChaseMode(ChaseOpponent)
            g_game.attack(boss)
            st.chaseTargets = (st.chaseTargets or 0) + 1
        end
        stepData.inSight = (stepData.inSight or 0) + 1
        -- (Arbiter list, 2026-12-23: in the Axe-Lord's third phase he left the tank for the Arcanist, the tank stood off
        -- and its Rally Cry, cast only with a monster within 3 tiles, lapsed; the Arcanist fell to 6%) the tank of a boss
        -- fight walks back to the boss whenever it is not next to it (2026-12-24: Challenge reaches 1 tile)
        if NightHands and NightHands.VOCN[player:getVocation()] == 'Vanguard' and dist(boss:getPosition(), me) > 1
                and not player:isWalking() and now() - (stepData.tankWalk or 0) > 1 then
            stepData.tankWalk = now()
            local bp = boss:getPosition()
            local sx = bp.x > me.x and -1 or (bp.x < me.x and 1 or 0)     -- the tile beside the boss on the tank's side
            local sy = bp.y > me.y and -1 or (bp.y < me.y and 1 or 0)
            if not player:autoWalk({ x = bp.x + sx, y = bp.y + sy, z = bp.z }) then player:autoWalk(bp) end
        end
    else
        -- (2026-12-22) the time after the boss fell is not time out of sight: the Gate Hound died in 37 s of a longer
        -- step and the tank's share read 15%
        if not (stepData.lastPct and stepData.lastPct <= 10) then stepData.outSight = (stepData.outSight or 0) + 1 end
        -- a boss that left the tank goes for the others (the Gate Hound fought the Ranger and the Mystic): with no
        -- recent sighting, the tank walks to the party member farthest from it in sight, then to the hall's centre
        local friend, fd = nil, 3
        if not stepData.seen then
            for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
                local cp = c:getPosition()
                if c:isPlayer() and not c:isLocalPlayer() and isParty(c:getShield()) and cp and cp.z == me.z and dist(cp, me) > fd then
                    friend, fd = cp, dist(cp, me)
                end
            end
        end
        if g_game.isAttacking() and g_game.getAttackingCreature() and g_game.getAttackingCreature():getName():lower() ~= step.boss:lower() then
            -- a summon or an add in the way: fight it as the hunt would
        elseif not fight(player, 3) then
            local goal = stepData.seen
            if goal and dist(goal, me) <= 1 then
                stepData.seen = nil
                goal = nil
            end
            goal = goal or friend or (step.home and toPos(step.home))
            if goal and dist(goal, me) > 1 and now() - (stepData.lastWalk or 0) > 1.5 then
                stepData.lastWalk = now()
                player:autoWalk(goal)
            end
        end
    end
    if now() - stepT >= (step.seconds or 60) then
        local a, b = stepData.inSight or 0, stepData.outSight or 0
        log(string.format('chase: %s in sight %d%% of the time', tostring(step.boss), math.floor(100 * a / math.max(1, a + b))))
        pcall(function() g_game.cancelAttackAndFollow() end)
        nextStep()
    end
end

-- (party playtests) pick up items lying next to you into the backpack: { "do": "pickup", "ids": [3359] } (no ids: anything)
function handlers.pickup(player)
    if not stepData.t then
        stepData.t = now()
        local pos = player:getPosition()
        for dx = -1, 1 do
            for dy = -1, 1 do
                local tile = g_map.getTile({ x = pos.x + dx, y = pos.y + dy, z = pos.z })
                local thing = tile and tile:getTopMoveThing()
                if thing and thing:isItem() and (not step.ids or #step.ids == 0 or table.contains(step.ids, thing:getId())) then
                    g_game.move(thing, { x = 65535, y = 64, z = 0 }, math.max(1, thing:getCount()))
                    log('picked up item ' .. thing:getId() .. ' at ' .. fmtPos(tile:getPosition()))
                    remember('picked up item ' .. thing:getId())
                end
            end
        end
        return
    end
    if now() - stepData.t > 1.5 then nextStep() end
end

-- (party playtests) drop junk on the floor under you, as a player does: { "do": "drop", "ids": [3577] }
-- "at": another tile; "max": no more than this many stacks. Last slot first: a stack that leaves the bag moves every
-- later one up a slot, so dropping from the front reached for empty slots and left half behind (guided test, 2026-12-28).
function handlers.drop(player)
    if not stepData.t then
        stepData.t = now()
        local pos, left = step.at and toPos(step.at) or player:getPosition(), step.max or 100
        for _, c in pairs(g_game.getContainers()) do
            local items = c:getItems()
            for i = #items, 1, -1 do
                local it = items[i]
                for _, id in ipairs(step.ids or {}) do
                    if left > 0 and it:getId() == id then
                        left = left - 1
                        g_game.move(it, pos, math.max(1, it:getCount()))
                        log('dropped item ' .. id .. ' x' .. it:getCount())
                    end
                end
            end
        end
        return
    end
    if now() - stepData.t > 1.5 then nextStep() end
end

-- (FD2 tests) use an item from the backpack on a map tile, as a player does with "Use with": a shovel on a truffle spot
-- { "do": "usewith", "id": 3457, "at": [x, y, z] }
function handlers.usewith(player)
    if not stepData.sent then
        local tile = g_map.getTile({ x = step.at[1], y = step.at[2], z = step.at[3] })
        local target = tile and tile:getTopUseThing()
        -- "creature": used on the creature standing there, as a player clicks the pony itself (The First Saddle's oat cake)
        if step.creature and tile and tile:getTopCreature() then target = tile:getTopCreature() end
        -- "name": the nearest creature of that name within 3 tiles, wherever it has stepped since (a grazing pony moves)
        if step.name then
            local me, best, bd = player:getPosition(), nil, 99
            for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
                local cp = c:getPosition()
                if c:getName():lower() == step.name:lower() and cp.z == me.z and dist(cp, me) < bd then best, bd = c, dist(cp, me) end
            end
            if best and bd <= 3 then target = best end
        end
        local done = false
        for _, c in pairs(g_game.getContainers()) do
            for _, it in ipairs(c:getItems()) do
                if not done and target and it:getId() == step.id then
                    g_game.useWith(it, target)
                    done = true
                end
            end
        end
        log(done and ('used item ' .. step.id .. ' on ' .. table.concat(step.at, ',')) or ('usewith: no item or no tile'))
        stepData.sent = now()
    elseif now() - stepData.sent > (step.gap or 2) then
        nextStep()
    end
end

-- (FD4/FD5 tests) drag an item from the backpack onto a map tile, as a player does (food on a fire, coins on the
-- Works Board): { "do": "throw", "id": 3582, "at": [x, y, z], "count": 1 }
function handlers.throw(player)
    if not stepData.t then
        stepData.t = now()
        local to = { x = step.at[1], y = step.at[2], z = step.at[3] }
        for _, c in pairs(g_game.getContainers()) do
            for _, it in ipairs(c:getItems()) do
                if it:getId() == step.id and not stepData.done then
                    stepData.done = true
                    local n = math.min(step.count or it:getCount(), math.max(1, it:getCount()))
                    g_game.move(it, to, n)
                    log('threw item ' .. step.id .. ' x' .. n .. ' to ' .. to.x .. ',' .. to.y .. ',' .. to.z)
                end
            end
        end
        if not stepData.done then log('throw: no item ' .. step.id .. ' in the backpack') end
        return
    end
    if now() - stepData.t > 1.5 then nextStep() end
end

-- (party playtests) buy and sell at an NPC's trade window, as a player does:
-- { "do": "trade", "buy": [["health potion", 50]], "sell": ["rat tail"] }   "sell": ["*"] sells all loot the NPC buys
-- (never potions, food, ammunition or what you wear); walk next to the NPC first
local FOOD = { [3577] = true, [3578] = true, [3582] = true, [3585] = true, [3586] = true, [3587] = true, [3588] = true,
    [3589] = true, [3590] = true, [3591] = true, [3592] = true, [3593] = true, [3595] = true, [3600] = true, [3601] = true,
    [3606] = true, [3607] = true, [3725] = true }
local tradeList
local KEEP = { [266] = true, [268] = true, [236] = true, [237] = true, [3447] = true, [3446] = true, [3448] = true,
    [3003] = true, [3457] = true, [3483] = true, [3277] = true, [2920] = true } -- (night run) and what a player keeps: rope, shovel, fishing rod, spears, torch
local function onOpenTrade(...)
    for _, a in ipairs({ ... }) do
        if type(a) == 'table' then tradeList = a end
    end
    if plan and plan.fair then NightHands.learnPrices(tradeList) end
end
local function bagCount(id)
    local n = 0
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            if it:getId() == id then n = n + math.max(1, it:getCount()) end
        end
    end
    return n
end
function handlers.trade(player)
    if not stepData.t0 then
        stepData.t0, tradeList = now(), nil
        talk('hi')
        return
    end
    if not stepData.asked and now() - stepData.t0 > 1.5 then
        stepData.asked = true
        g_game.talkChannel(MessageModes.NpcTo, 0, 'trade')
        return
    end
    if not tradeList then
        if now() - stepData.t0 > 8 then
            log('trade: no trade window opened')
            nextStep()
        end
        return
    end
    if stepData.done then
        if now() - stepData.done > 2 then
            pcall(function() g_game.closeNpcTrade() end)
            g_game.talkChannel(MessageModes.NpcTo, 0, 'bye')
            nextStep()
        end
        return
    end
    -- one trade action a second: the server answers "You are exhausted" to a sell and a buy in the same moment
    if not stepData.queue then
        local q = {}
        for _, e in ipairs(step.sell or {}) do
            for _, it in pairs(tradeList) do
                local id = it[1] and it[1]:getId()
                if id and (it[5] or 0) > 0 and ((e == '*' and not KEEP[id] and not FOOD[id]) or it[2]:lower() == e:lower()) then
                    local n = math.min(bagCount(id), 100)
                    if n > 0 then
                        q[#q + 1] = function()
                            g_game.sellItem(it[1], n, true)
                            log(string.format('trade: sold %d %s at %d each', n, it[2], it[5]))
                            remember(string.format('sold %d %s for %d gold', n, it[2], it[5] * n))
                        end
                    end
                end
            end
        end
        for _, b in ipairs(step.buy or {}) do
            local name, found = b[1]:lower(), nil
            for _, it in pairs(tradeList) do
                if it[2]:lower() == name and (it[4] or 0) > 0 then found = it end
            end
            if found then
                local left = b[2]
                while left > 0 do
                    local k = math.min(left, 100)
                    q[#q + 1] = function()
                        g_game.buyItem(found[1], k, step.ignoreCap == true, false)
                        log(string.format('trade: bought %d %s at %d each', k, found[2], found[4]))
                        remember(string.format('bought %d %s for %d gold', k, found[2], k * found[4]))
                    end
                    left = left - k
                end
            else
                local names = {}
                for _, it in pairs(tradeList) do
                    if (it[4] or 0) > 0 then names[#names + 1] = it[2] .. ' ' .. it[4] end
                end
                remember('trade: ' .. name .. ' is not sold here. Sold: ' .. table.concat(names, ', '))
            end
        end
        stepData.queue, stepData.next = q, now() + 0.5
        return
    end
    if now() < stepData.next then return end
    local f = table.remove(stepData.queue, 1)
    if f then
        f()
        stepData.next = now() + 1.2
        return
    end
    stepData.done = now()
end

-- closed doors a walk may open on its own: the Arrival Yard's gates (scripts/spirebound/tutorial.lua, C1). Like a
-- player, the pilot clicks the gate in its way; the server says why if it stays shut.
local OPENABLE = { [1638] = true }
-- (party run 2, 2026-12-22) a walk on the right floor that a staircase carries to another floor: the player steps
-- straight back onto the stairs it came off (the Vanguard left Banker Ansel over the stairs beside him and spent the
-- evening upstairs, every walk to the ground floor failing)
local walkPrev
local function floorChangeAt(t)
    local tile = g_map.getTile(t)
    if not tile then return false end
    for _, th in ipairs(tile:getThings() or {}) do
        local ok, fc = pcall(function()
            local tt = g_things.getThingType(th:getId(), 0)
            return tt and tt:hasFloorChange()
        end)
        if ok and fc then return true end
    end
    return false
end
local function stairsBack(player, pos, to)
    local prev = walkPrev
    walkPrev = { x = pos.x, y = pos.y, z = pos.z }
    if prev and prev.z ~= pos.z and prev.z == to.z and not step.arrive_z then
        stepData.backDown = now() + 8
        log('a staircase took me from ' .. fmtPos(prev) .. ' to ' .. fmtPos(pos) .. ': back onto it')
    end
    if not stepData.backDown or now() > stepData.backDown or pos.z == to.z or player:isWalking() then return false end
    local dirs = { { 0, 1, South }, { 0, -1, North }, { 1, 0, East }, { -1, 0, West }, { 1, 1, SouthEast },
        { -1, 1, SouthWest }, { 1, -1, NorthEast }, { -1, -1, NorthWest } }
    for _, d in ipairs(dirs) do
        if floorChangeAt({ x = pos.x + d[1], y = pos.y + d[2], z = pos.z }) then
            g_game.walk(d[3])
            return true
        end
    end
    return false
end

local function openDoorToward(player, to)
    local pos = player:getPosition()
    for dx = -1, 1 do
        for dy = -1, 1 do
            local p = { x = pos.x + dx, y = pos.y + dy, z = pos.z }
            local tile = (dx ~= 0 or dy ~= 0) and g_map.getTile(p)
            local top = tile and tile:getTopUseThing()
            if top and top:isItem() and OPENABLE[top:getId()] and dist(p, to) < dist(pos, to) then
                g_game.use(top)
                log('opened the gate at ' .. fmtPos(p))
                return true
            end
        end
    end
    return false
end

-- no path because a closed gate is in the way (the client never plans through a closed door): the tile in front of
-- the nearest gate that lies towards the goal
local function frontOfGate(player, to)
    local pos = player:getPosition()
    local best, bestD
    for dx = -12, 12 do
        for dy = -12, 12 do
            local p = { x = pos.x + dx, y = pos.y + dy, z = pos.z }
            local tile = g_map.getTile(p)
            local top = tile and tile:getTopUseThing()
            if top and top:isItem() and OPENABLE[top:getId()] and dist(p, to) < dist(pos, to) then
                local d = dist(pos, p)
                if not bestD or d < bestD then
                    local side = pos.x < p.x and -1 or (pos.x > p.x and 1 or 0)
                    best, bestD = { x = p.x + side, y = p.y, z = p.z }, d
                end
            end
        end
    end
    return best
end

function handlers.walk(player)
    local to, pos = toPos(step.to), player:getPosition()
    -- (night run) on the way to an NPC: once the NPC is on screen, walk to the free tile next to where it really
    -- stands (the client's own pathfinder knows the doors); within talking range is there
    local seen
    if step.npc then
        for _, c in ipairs(g_map.getSpectators(pos, false) or {}) do
            if c:isNpc() and c:getName() == step.npc and c:getPosition().z == pos.z then seen = c:getPosition() end
        end
        if seen and dist(pos, seen) <= (step.within or 3) then -- NPCs hear you from 3 tiles (within: closer, NR8)
            local name = step.npc
            while step and step['do'] == 'walk' and step.npc == name do nextStep() end
            return
        end
        if seen and not player:isWalking() and now() - (stepData.npcWalk or 0) > 1.5 then
            stepData.npcWalk = now()
            for _, d in ipairs({ { 0, 1 }, { 0, -1 }, { 1, 0 }, { -1, 0 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 },
                    { 0, 2 }, { 2, 0 }, { -2, 0 }, { 0, -2 } }) do
                local t = { x = seen.x + d[1], y = seen.y + d[2], z = seen.z }
                local tile = g_map.getTile(t)
                if tile and tile:isWalkable() and player:autoWalk(t) then
                    stepData.lastMove = now()
                    return
                end
            end
        end
        if seen then
            stepData.seenSince = stepData.seenSince or now()
            if now() - stepData.seenSince < 8 then return end -- (then the planned walk below, with its time limit)
        end
    end
    if step.near and pos.z == step.near[3] and dist(pos, toPos(step.near)) <= (step.within or 2) then
        local near = step.near
        while step and step['do'] == 'walk' and step.near and step.near[1] == near[1] and step.near[2] == near[2] do
            nextStep()
        end
        return
    end
    local goalTile = pos.z == to.z and dist(pos, to) == 1 and g_map.getTile(to)
    -- arrive_z counts only near the goal (the first party run, 2026-12-21: a staircase in Hearthgate took the party
    -- "up one floor" on its way to the labyrinth's teleport)
    local arrived = (step.arrive_z and pos.z == step.arrive_z
            and math.max(math.abs(pos.x - to.x), math.abs(pos.y - to.y)) <= (step.arrive_within or 10))
        or (pos.z == to.z and dist(pos, to) == 0)
        or (goalTile and goalTile:getTopCreature() ~= nil and not step.arrive_z)   -- beside a goal someone stands on
    if arrived then
        if g_game.isAttacking() and step.fight ~= false and fight(player, NEAR) then return end
        return nextStep()
    end
    if stairsBack(player, pos, to) then return end
    if now() - stepT > (step.timeout or 90) then
        log('TIMEOUT walking to ' .. fmtPos(to) .. ', stopped at ' .. fmtPos(pos))
        return nextStep()
    end
    -- (night run) a player walks on past monsters and fights only what blocks the way: one that has kept it from
    -- moving for 2 seconds (or the one it is already fighting)
    local blocked = not plan.fair or g_game.isAttacking() or now() - (stepData.lastStep or stepT) > 2
    if plan.fair and player:getHealth() < 0.35 * player:getMaxHealth() and now() - (stepData.lastStep or stepT) < 4 then
        blocked = false -- badly hurt and still moving: keep going, do not stop to fight
        if g_game.isAttacking() then g_game.cancelAttack() end
    end
    -- (proof 2026-12-23: pinned in the Waspgrass tunnel, a Vanguard killed 290 wasps in ten minutes and never left,
    -- the nest filling each gap) after a minute of fighting on one walk it breaks off every 20 seconds and tries
    -- three seconds of walking on, as a player pushes through instead of clearing a nest that keeps coming
    if plan.fair and (stepData.fightExt or 0) > 60 and player:getHealth() >= 0.5 * player:getMaxHealth() then
        if now() - (stepData.breakT or 0) > 23 then
            stepData.breakT = now()
            log('pushing on through the monsters toward ' .. fmtPos(to))
        end
        if now() - stepData.breakT < 3 then
            blocked = false
            if g_game.isAttacking() then g_game.cancelAttack() end
        end
    end
    if step.fight ~= false and blocked and fight(player, NEAR) then
        stepData.lastMove = now()
        -- (night run) time spent fighting is not time lost walking, up to 90 seconds a step (NR16: surrounded by seven
        -- wolves on a walk, a Ranger fought on for good and its batch outran the tester's 15-minute wait)
        -- (lead, 2026-12-23: "a tester pinned by monsters fights its way out instead of trying to walk") two or more
        -- monsters next to it is pinned: it fights them all down (up to 10 minutes) before the walk counts again; the
        -- Meadow Wasps in the Waspgrass tunnel timed out three walks in a row on the old 90 seconds
        local adj = 0
        for _, m in ipairs(monsters(player)) do if m.d <= 1 then adj = adj + 1 end end
        if plan.fair and (stepData.fightExt or 0) < (adj >= 2 and 600 or 90) then
            stepT = stepT + TICK / 1000
            stepData.fightExt = (stepData.fightExt or 0) + TICK / 1000
        end
        return
    end
    if not stepData.lastPos or dist(stepData.lastPos, pos) > 0 or stepData.lastPos.z ~= pos.z then
        stepData.lastPos, stepData.lastMove, stepData.lastStep = pos, now(), now()
    end
    if not player:isWalking() and now() - (stepData.lastWalk or 0) > 1 then
        stepData.lastWalk = now()
        if now() - (stepData.lastMove or stepT) > 1.5 and now() - (stepData.lastDoor or 0) > 3 then
            -- not getting anywhere: a closed gate may be in the way (the client never plans a path through one)
            if openDoorToward(player, to) then
                stepData.lastDoor = now()
                return
            end
            -- (night run, triage 2026-12-06: using whatever stood in the way read signs and clicked trees; removed)
            local front = frontOfGate(player, to)
            if front and dist(front, player:getPosition()) > 0 and player:autoWalk(front) then
                stepData.lastDoor = now()
                return
            end
        end
        local ok = player:autoWalk(to)
        if not ok then
            -- the goal tile itself is taken (a grazing pony stands on it: proof f2_stable, 2026-12-09, ten minutes stuck):
            -- the nearest free tile beside it, as a player stops next to whatever is standing there
            local tile = g_map.getTile(to)
            if tile and tile:getTopCreature() then
                for _, d in ipairs({ { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, -1 } }) do
                    local q = { x = to.x + d[1], y = to.y + d[2], z = to.z }
                    local qt = g_map.getTile(q)
                    if not ok and qt and qt:isWalkable() and not qt:getTopCreature() then ok = player:autoWalk(q) end
                end
            end
        end
        if not ok and plan.fair then
            -- (night run) the client found no path: one step toward the goal by hand, as a player taps an arrow key
            local dx = to.x > pos.x and 1 or (to.x < pos.x and -1 or 0)
            local dy = to.y > pos.y and 1 or (to.y < pos.y and -1 or 0)
            local dirs = { ['1,0'] = East, ['-1,0'] = West, ['0,1'] = South, ['0,-1'] = North, ['1,1'] = SouthEast,
                ['1,-1'] = NorthEast, ['-1,1'] = SouthWest, ['-1,-1'] = NorthWest }
            local tries = { dx .. ',' .. dy, dx .. ',0', '0,' .. dy }
            local k = tries[((stepData.tap or 0) % 3) + 1]
            stepData.tap = (stepData.tap or 0) + 1
            if dirs[k] then g_game.walk(dirs[k]) end
        end
        if not ok and not stepData.noPath then
            stepData.noPath = true
            log('no path from ' .. fmtPos(pos) .. ' to ' .. fmtPos(to) .. ' (too far, or blocked)')
        end
    end
    -- (night run, triage 2026-12-07) a planned waypoint nobody can stand on (the plaza on the way to Merchant Wenna):
    -- after 4 s without a step, go on to the next waypoint, as a player clicks a bit further on
    local nxt = plan.steps[idx + 1]
    if plan.fair and nxt and nxt['do'] == 'walk' and dist(pos, to) <= 8 and now() - (stepData.lastMove or stepT) > 4 then
        log('waypoint skipped at ' .. fmtPos(pos) .. ': cannot reach ' .. fmtPos(to))
        return nextStep()
    end
    -- (level 28 band run, 2026-12-22) a waypoint whose own tile is taken (The Fallen Bastion's loop at 1352,1131, The
    -- Old Quarry's at 1258,1116: 19 STUCK lines, 10 s each) is reached once it stands within 2 tiles of it
    if plan.fair and to.z == pos.z and dist(pos, to) <= 2 and now() - (stepData.lastMove or stepT) > 4 then
        log('close enough to ' .. fmtPos(to) .. ' at ' .. fmtPos(pos))
        return nextStep()
    end
    if now() - (stepData.lastMove or stepT) > 10 then
        log('STUCK at ' .. fmtPos(pos) .. ' trying to reach ' .. fmtPos(to))
        return nextStep()
    end
end

-- the best potion of a kind in the bag (strongest first); one the server refused (level or class) is not tried again
local HEALTH_POTIONS, MANA_POTIONS, refusedPotion, lastPotionTried = { 239, 236, 266 }, { 238, 237, 268 }, {}, nil
potionsLeft = function()
    local h, m = 0, 0
    for _, id in ipairs(HEALTH_POTIONS) do h = h + bagCount(id) end
    for _, id in ipairs(MANA_POTIONS) do m = m + bagCount(id) end
    return h, m
end
local lastPotionAt = 0
local function bestPotion(list)
    for _, id in ipairs(list) do
        if not NightHands.potionStillRefused(refusedPotion[id], now()) and bagCount(id) > 0 then return id end
    end
    -- nothing seen in an open container (Floor 2 walk, 2026-12-08: in a fresh client the bag stayed shut, so the Pilot
    -- kept reaching for a plain potion it did not carry and died with 80 strong ones): try the others, strongest first;
    -- one the game refuses ("Sorry, not possible": not carried) is skipped from then on
    for _, id in ipairs(list) do
        if not NightHands.potionStillRefused(refusedPotion[id], now()) then return id end
    end
    return list[#list]
end

local function sample(player)
    local list = monsters(player)
    local nextTo = 0
    for _, m in ipairs(list) do
        if m.d <= 1 then nextTo = nextTo + 1 end
    end
    local hp = math.floor(100 * player:getHealth() / math.max(1, player:getMaxHealth()))
    for _, s in ipairs({ st, total }) do
        s.samples = s.samples + 1
        s.seenSum, s.nextSum = s.seenSum + #list, s.nextSum + nextTo
        s.seenMax, s.nextMax = math.max(s.seenMax, #list), math.max(s.nextMax, nextTo)
        s.minHp = math.min(s.minHp, hp)
    end
    if now() - lastSample >= 2 then
        lastSample = now()
        local fps = g_app.getFps and g_app.getFps() or 0
        -- the cap again: the options window's own limit loads after this module
        if fps > fpsCap() * 1.2 then pcall(function() g_app.setMaxFps(fpsCap()) end) end
        for _, s in ipairs({ st, total }) do
            s.fpsMin = math.min(s.fpsMin or 999, fps > 0 and fps or 999)
            if fps > 0 and fps < fpsCap() * 2 / 3 then s.lowFps = (s.lowFps or 0) + 1 end
        end
        log(string.format('   at %s  health %d%%  in sight %d  next to you %d%s  fps %d', fmtPos(player:getPosition()), hp, #list, nextTo,
            g_game.isAttacking() and '  fighting' or '', fps))
    end
    local potionAt = plan.fair and NightHands.potionAt(player:getVocation()) or 45
    -- round 6 (2026-12-08): under a swarm, drink sooner (an Arcanist with 5 Dust Striders on it first reached for a
    -- potion at 40% and was dead two seconds later)
    if not plan.fair and nextTo >= 3 then potionAt = math.max(potionAt, 70) end
    -- (party run 7, 2026-12-22) in a party's boss fight the tank drinks as a raid's tank does: from 65%, as often as the
    -- game lets it (once a second). At 35% every 2 s the Vanguard drank 3 potions while the Axe-Lord took 2,363 health
    -- off it in 87 seconds; the casters heal with spells and keep their own lower mark
    local bossFight = step and (step['do'] == 'chase' or step['do'] == 'assist')
    if bossFight and NightHands and NightHands.VOCN[player:getVocation()] == 'Vanguard' then potionAt = math.max(potionAt, 65) end
    if bossFight and NightHands and NightHands.VOCN[player:getVocation()] == 'Ranger' then potionAt = math.max(potionAt, 55) end
    local potionGap = bossFight and 1.05 or 2
    if hp < potionAt and not plan.noPotions and now() - lastPotion > potionGap then -- PvP tests of killing blows turn this off
        lastPotion = now()
        if plan.fair and bagCount(bestPotion(HEALTH_POTIONS)) == 0 then return end -- (night run) none left: nothing to drink
        local ok = pcall(function() lastPotionTried, lastPotionAt = bestPotion(HEALTH_POTIONS), now(); g_game.useInventoryItemWith(lastPotionTried, player) end)
        st.potions, total.potions = st.potions + 1, total.potions + 1
        log('health ' .. hp .. '%: drinking a potion' .. (ok and '' or ' (failed)'))
    end
end

-- eat like a player (food gives health and mana regeneration): one piece every 20 s until "You are full"; with no food
-- in the bag, a character that knows Hearth Ration makes some out of a fight
local lastEat, fullUntil = 0, 0
local function eat(player)
    if plan.noFood or not g_game.isOnline() then return end
    local t = now()
    if t - lastEat < 20 or t < fullUntil then return end
    lastEat = t
    for _, c in pairs(g_game.getContainers()) do
        for _, it in ipairs(c:getItems()) do
            -- (night run) eats the rat's cheese like any food, as a hungry newcomer would: since NR6(b) the Arrival
            -- Yard's loot gate stays open once the autolooted cheese has been in the backpack (tutorial.lua noteCheese)
            if FOOD[it:getId()] then
                g_game.use(it)
                foodEaten = foodEaten + 1
                log('ate item ' .. it:getId())
                return
            end
        end
    end
    if kit and kit.food and kit.food[1] and not g_game.isAttacking()
            and player:getMana() >= kit.food[1].mana + 40 then
        talk(kit.food[1].words)
        log('no food: casting ' .. kit.food[1].words)
    end
end

-- "pilot fightkit: attack=words/mana/cd/range,...; heal=words/mana/cd,...; skills=words/cd,..."
local function parseKit(text)
    local function part(name)
        return text:match(name .. '=([^;]*)') or ''
    end
    local k = { attack = {}, heal = {}, skills = {} }
    for e in part('attack'):gmatch('[^,]+') do
        local w, m, cd, r, dir = e:match('^%s*(.-)/(%d+)/(%d+)/(%d+)(/?d?)%s*$')
        if w then table.insert(k.attack, { words = w, mana = tonumber(m), cd = tonumber(cd), range = tonumber(r), dir = dir == '/d' }) end
    end
    for e in part('heal'):gmatch('[^,]+') do
        local w, m, cd = e:match('^%s*(.-)/(%d+)/(%d+)$')
        if w then table.insert(k.heal, { words = w, mana = tonumber(m), cd = tonumber(cd) }) end
    end
    k.ally, k.buff, k.food, k.shield = {}, {}, {}, {}
    -- (FW4 rerun, 2026-12-22) the mana shield (Mana Ward, Mist Veil): kept up by useKit whenever there is a fight
    for e in part('shield'):gmatch('[^,]+') do
        local w, m, cd, dur = e:match('^%s*(.-)/(%d+)/(%d+)/(%d+)$')
        if w then table.insert(k.shield, { words = w, mana = tonumber(m), cd = tonumber(cd), dur = tonumber(dur) }) end
    end
    for e in part('ally'):gmatch('[^,]+') do -- heals for party members: kind "target" (say the name) or "party"
        local w, m, cd, kind = e:match('^%s*(.-)/(%d+)/(%d+)/(%a+)$')
        if w then table.insert(k.ally, { words = w, mana = tonumber(m), cd = tonumber(cd), kind = kind }) end
    end
    for e in part('buff'):gmatch('[^,]+') do -- taunts, party buffs, damage reduction (cast in a fight)
        local w, m, cd, kind, dur = e:match('^%s*(.-)/(%d+)/(%d+)/([%a_]+)/(%d+)$')
        if w then table.insert(k.buff, { words = w, mana = tonumber(m), cd = tonumber(cd), kind = kind, dur = tonumber(dur) }) end
    end
    for e in part('food'):gmatch('[^,]+') do -- a spell that makes food (Hearth Ration)
        local w, m, cd = e:match('^%s*(.-)/(%d+)/(%d+)$')
        if w then table.insert(k.food, { words = w, mana = tonumber(m), cd = tonumber(cd) }) end
    end
    for e in part('skills'):gmatch('[^,]+') do
        local w, cd = e:match('^%s*(.-)/(%d+)$')
        if w then table.insert(k.skills, { words = w, mana = 0, cd = tonumber(cd), range = 1 }) end
    end
    return k
end

local function cast(e, kind)
    talk(e.words)
    if plan.fair then NightHands.cast(e) end
    ready[e.key or e.words] = now() + math.max(e.cd, (e.dur or 0) - 5) + 0.2
    for _, s in ipairs({ st, total }) do
        s.casts, s.mana = s.casts + 1, s.mana + (e.mana or 0)
    end
    log(kind .. ': ' .. e.words)
end

-- party members (the shields over their heads) in sight on this floor
local healerHurt = 0
local function partyAround(player)
    local me = player:getPosition()
    for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
        local cp = c:getPosition()
        if c:isPlayer() and not c:isLocalPlayer() and isParty(c:getShield()) and cp and cp.z == me.z then return true end
    end
    return false
end
-- fight like a player: heal when hurt, drink mana when low, and weave attack spells into the fight
-- (Jay, 2026-12-22: "i dont want them just spamming the best most expensive spell") the fight as a player plays it
-- (tools/gen_rotation.py, docs/playtests/night/ROTATIONS.md): a boss fight, a long fight on one target, and a
-- fight going badly change what is worth the mana
local fightSince = {}  -- creature id -> when it was first attacked
local TAUNT_EVERY, lastTauntAt = 5.5, 0 -- Challenge holds 6 s: a held boss or pull is recast as the hold runs out
local rallyHeard = {}  -- player name -> when it was last heard casting Rally Cry (a cast spell's words are said aloud)
local function bossy()
    return step and (step['do'] == 'chase' or step['do'] == 'assist' or step.boss) and true or false
end
-- (lead, 2026-12-24: "a player does not recast the taunt on a clock while hunting") Challenge only (a) to peel: a
-- monster within 1 tile of the tank stands next to another party member (the client cannot see a monster's target;
-- one beside a mate is hitting it), or (b) to keep a hold: a boss fight or a party pull (two or more within 1) and the
-- last cast 5.5 s old. Hunting alone it never casts it. Returns the reason, or nil
local function tauntWhy(player, t)
    if not partyAround(player) then return nil end
    local me, mates, near = player:getPosition(), {}, 0
    for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
        local cp = c:getPosition()
        if c:isPlayer() and not c:isLocalPlayer() and isParty(c:getShield()) and cp and cp.z == me.z then mates[#mates + 1] = cp end
    end
    for _, m in ipairs(monsters(player)) do
        if m.d <= 1 then
            near = near + 1
            local mp = m.c:getPosition()
            for _, cp in ipairs(mates) do
                if mp and dist(mp, cp) <= 1 then return 'peel ' .. m.c:getName() .. ' off a party member' end
            end
        end
    end
    if near > 0 and (bossy() or near >= 2) and t - (lastTauntAt or 0) >= TAUNT_EVERY then
        return bossy() and 'hold the boss' or 'hold the pull'
    end
    return nil
end
local function longFight()
    local c = g_game.getAttackingCreature and g_game.getAttackingCreature()
    if not c then return false end
    local id = c:getId()
    fightSince[id] = fightSince[id] or now()
    return now() - fightSince[id] > 10
end
local function goingBadly(player, hp)
    local adj = 0
    for _, m in ipairs(monsters(player)) do
        if m.d <= 1 then adj = adj + 1 end
    end
    return hp < 0.5 or adj >= 3
end
-- the monsters an area spell would hit: round the caster for rings, squares, waves and beams, round the target for a
-- spell aimed at it
local function crowdFor(player, shape, target)
    local around, r = player:getPosition(), 1
    if shape and shape:find('^target') then
        around, r = target and target:getPosition() or around, tonumber(shape:match('%d')) or 1
    elseif shape == 'ring2' then r = 2
    elseif shape == 'ring3' then r = 3
    elseif shape and (shape:find('wave') or shape:find('beam')) then r = 3 end
    local n = 0
    for _, m in ipairs(monsters(player)) do
        if dist(m.c:getPosition(), around) <= r then n = n + 1 end
    end
    return n
end

local function useKit(player)
    if plan.noSpells or not kit then return end
    local hp = player:getHealth() / math.max(1, player:getMaxHealth())
    local mana, maxMana = player:getMana(), math.max(1, player:getMaxMana())
    local t = now()
    -- (Jay, 2026-12-09: "mystics and arcanists should be using mana shields ... the casters are very weak without mana
    -- shields") a mana shield is kept up whenever there is hunting about: cast when it is not on and monsters are in
    -- sight or a fight is on, recast the moment it drops
    local shielded = PlayerStates and PlayerStates.ManaShield and bit.band(player:getStates(), PlayerStates.ManaShield) > 0
    if not shielded and PlayerStates and PlayerStates.NewManaShield then
        shielded = bit.band(player:getStates(), PlayerStates.NewManaShield) > 0
    end
    -- (Jay, 2026-12-26: "ALL the time. there is no reason for them to never have mana shield up") up on every step
    -- outside a protection zone, monsters in sight or not
    local inPz = PlayerStates and PlayerStates.Pz and bit.band(player:getStates(), PlayerStates.Pz) > 0
    if #(kit.shield or {}) > 0 and not shielded and (not inPz or g_game.isAttacking() or #monsters(player) > 0) then
        local e = kit.shield[1]
        if mana >= e.mana and t >= (ready[e.words] or 0) then return cast(e, 'mana shield') end
    end
    local healAt = plan.fair and NightHands.healAt(player:getVocation()) or 0.6
    if hp < healAt and t - lastHealCast >= 1.1 then
        for _, e in ipairs(kit.heal) do
            if plan.fair then NightHands.considered(e) end
            if mana >= e.mana and t >= (ready[e.words] or 0) and (not e.last or hp < 0.35) then
                lastHealCast = t
                log(('heal at %d%% health'):format(math.floor(hp * 100)))   -- the health the heal was cast at (proof heal_marks)
                return cast(e, 'heal spell')
            end
        end
    end
    -- (party play) heal a hurt party member: a group heal when two or more are hurt, else the one lowest on health.
    -- (the raid session's Axe-Lord fights, 2026-12-22) a healer in a party heals first, as a raid's healer does: the tank
    -- is kept above 80%, the others above 70%, and the attack spells get only the mana left over (below). It used to heal
    -- only below 65%, the tank drinks from 65%, so the tank's potions always went first: 5 heals in 3 minutes, Springtide
    -- never cast. The group heal reaches 3 tiles round the caster, so it counts only those that close.
    local hurt, groupHurt = {}, 0
    if #(kit.ally or {}) > 0 then
        local me = player:getPosition()
        for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
            local cp = c:getPosition()
            local pct = c:getHealthPercent()
            -- (Jay, 2026-12-22: "the healers need to heal the tank when he drops below 90% health. its top priority tank
            -- stays alive") the tank below 90%, the others below 70%
            local at = c:getName():find('Vanguard') and 90 or 70
            if c:isPlayer() and not c:isLocalPlayer() and isParty(c:getShield()) and cp and cp.z == me.z and dist(cp, me) <= 7
                    and pct < at and pct > 0 then
                hurt[#hurt + 1] = c
                if dist(cp, me) <= 3 then groupHurt = groupHurt + 1 end
            end
        end
        if hp < 0.8 then groupHurt = groupHurt + 1 end
        table.sort(hurt, function(a, b) return a:getHealthPercent() < b:getHealthPercent() end)
    end
    healerHurt = #hurt
    if #(kit.ally or {}) > 0 and t - lastHealCast >= 1.1 then
        if hurt[1] then
            for _, e in ipairs(kit.ally) do
                if t >= (ready[e.words] or 0) and mana >= e.mana then
                    if e.kind == 'party' and groupHurt >= 2 then
                        lastHealCast = t
                        return cast(e, 'party heal')
                    elseif e.kind == 'target' then
                        lastHealCast = t
                        return cast({ words = e.words .. ' "' .. hurt[1]:getName() .. '"', key = e.words, mana = e.mana, cd = e.cd },
                            'heal ' .. hurt[1]:getName() .. ' (' .. hurt[1]:getHealthPercent() .. '%)')
                    end
                end
            end
        end
    end
    -- mana potions the way players use them: casters (a big mana pool) top up in a fight; fighters, whose small pool
    -- refills on its own, drink one only when hurt and short of the mana for their healing spell
    local cheapestHeal = kit.heal[1] and kit.heal[1].mana or math.huge
    local shieldOn = PlayerStates and PlayerStates.ManaShield and bit.band(player:getStates(), PlayerStates.ManaShield) > 0
    -- (Jay, 2026-12-22, the lead's rotation rule e) mana potions for speed only on a grind-phase trip (step.speed, set by
    -- the head while its gold is over the floor), in a boss fight, or when the fight is going badly; the heal, the
    -- shield and a party healer's mana are always kept up
    local speedOk = not plan.fair or (step and step.speed) or bossy() or goingBadly(player, hp)
    local wantMana = (speedOk and maxMana >= 200 and mana / maxMana < 0.3 and g_game.isAttacking())
        -- (Jay, 2026-12-22: heal spells "below 70-80%") the mana for the heal comes first: a fighter below its heal mark
        -- without the mana for its heal drinks a mana potion
        -- (2026-12-26) from 75%, not from the 90% it now heals at: a scratch is not worth a potion
        or (hp < (plan.fair and math.min(0.75, NightHands.healAt(player:getVocation())) or 0.5) and mana < cheapestHeal and maxMana >= cheapestHeal)
        -- (Jay, 2026-12-26: casters "heal mana with potion at 70% mana") whatever the trip is for
        or (plan.fair and NightHands.manaAt(player:getVocation()) and maxMana >= 150
            and mana / maxMana < NightHands.manaAt(player:getVocation()) and (g_game.isAttacking() or #monsters(player) > 0))
        -- (Jay, 2026-12-09) behind a mana shield, damage takes mana: keep it over half with mana potions
        or (shieldOn and mana / maxMana < 0.5 and (g_game.isAttacking() or #monsters(player) > 0))
        -- a caster without a shield keeps the mana for its healing spells up the same way
        -- (2026-12-22) a party's healer keeps half its mana for heals while anyone near it is hurt or fighting
        or (plan.fair and #(kit.ally or {}) > 0 and maxMana >= 150 and mana / maxMana < 0.5 and partyAround(player)
            and (#hurt > 0 or g_game.isAttacking() or #monsters(player) > 0))
        or (speedOk and plan.fair and #(kit.heal or {}) > 0 and maxMana >= 150 and mana / maxMana < 0.4 and g_game.isAttacking()
            and NightHands and (NightHands.VOCN[player:getVocation()] == 'Arcanist' or NightHands.VOCN[player:getVocation()] == 'Mystic'))
    -- (2026-12-22, the spell session's measuring) a fighter with a crowd on it and its area spell ready but not the mana
    -- for it (and its heal) drinks a mana potion to cast it, as a player would: the Vanguard weighed its area spell about
    -- 2,000 times a measuring cell and cast it 2 or 3 times, its small pool kept for Second Wind
    local forArea = nil
    if not wantMana and plan.fair and NightHands and speedOk then
        local voc = NightHands.VOCN[player:getVocation()]
        if voc == 'Vanguard' or voc == 'Ranger' then
            local close = 0
            for _, m in ipairs(monsters(player)) do
                if m.d <= 2 then close = close + 1 end
            end
            local hm = (kit.heal[1] and not kit.heal[1].last) and kit.heal[1].mana or 0
            if close >= 2 then
                for _, e in ipairs(kit.attack or {}) do
                    if e.area and e.mana > 0 and t >= (ready[e.words] or 0) and mana < e.mana + hm and maxMana >= e.mana + hm then
                        forArea = e
                        break
                    end
                end
            end
        end
        wantMana = forArea ~= nil
    end
    -- (night run 2026-12-09) none in the bag: nothing to drink (it tried 2,370 times a night, each "Sorry, not possible",
    -- and counted every try as a mana potion drunk)
    if wantMana and plan.fair and bagCount(bestPotion(MANA_POTIONS)) == 0 then wantMana = false end
    -- (PL2 raid, 2026-12-23) health first: below half health with a health potion in the bag, no mana potion (they share
    -- the game's potion cooldown; the Axe-Lord's tank drank mana for area spells and died in 18 s without a health potion)
    local healthFirst = hp < 0.5 and bagCount(bestPotion(HEALTH_POTIONS)) > 0
    if healthFirst then wantMana = false end
    if wantMana and not plan.noPotions and t - lastManaPotion > 2 and t - lastPotion > 1 then
        lastManaPotion = t
        pcall(function() lastPotionTried, lastPotionAt = bestPotion(MANA_POTIONS), now(); g_game.useInventoryItemWith(lastPotionTried, player) end)
        st.manaPots, total.manaPots = st.manaPots + 1, total.manaPots + 1
        log('mana ' .. math.floor(100 * mana / maxMana) .. '%: drinking a mana potion' .. (forArea and ' for an area spell' or ''))
    end
    -- (Jay, 2026-12-22: "vanguard needs to be spamming the spell to draw aggro") the tank of a boss fight casts its
    -- taunt (Rally Cry, level 15, 30 mana, every 2 s since 4985f88d) the moment it is ready, keeping the mana for a heal and drinking for it
    if step and step['do'] == 'chase' and NightHands and NightHands.VOCN[player:getVocation()] == 'Vanguard' then
        local hm = kit.heal[1] and kit.heal[1].mana or 0
        -- (PL2 raid, 2026-12-23) only with a monster in its reach: the tank cast it 28 times at the door, 10 tiles from
        -- the Axe-Lord, emptying its mana while the boss killed the casters. (2026-12-24) Challenge reaches 1 tile
        local inReach = false
        for _, m in ipairs(monsters(player)) do
            if m.d <= 1 then inReach = true end
        end
        -- (raid Horn Brute, 2026-12-23: the tank weighed its damage spells 387 times in 856 s and cast none; party damage
        -- 42 a second) Rally Cry holds for 6 s: recast as the hold runs out (every 4.5 s), not whenever the 2 s cooldown
        -- is over, so the 15 mana a second it was burning is a third of that and the rest goes on damage
        for _, e in ipairs(kit.buff or {}) do
            local why = e.kind == 'taunt' and inReach and t >= (ready[e.words] or 0) and tauntWhy(player, t)
            if why then
                if mana >= e.mana + hm then lastTauntAt = t; return cast(e, 'taunt: ' .. why) end
                if not plan.noPotions and not healthFirst and t - lastManaPotion > 2 and t - lastPotion > 1 and bagCount(bestPotion(MANA_POTIONS)) > 0 then
                    lastManaPotion = t
                    pcall(function() lastPotionTried, lastPotionAt = bestPotion(MANA_POTIONS), now(); g_game.useInventoryItemWith(lastPotionTried, player) end)
                    st.manaPots, total.manaPots = st.manaPots + 1, total.manaPots + 1
                    log('mana ' .. math.floor(100 * mana / maxMana) .. '%: drinking a mana potion for the taunt')
                end
            end
        end
        -- (lead, from the boss-fight session, 2026-12-24) a Vanguard below level 20 has no taunt (Challenge is a level 20
        -- spell), so nothing made it drink in a boss fight and its strikes stopped once its small pool was spent: with the
        -- boss in reach and not the mana for its cheapest strike and its heal, it drinks for them
        local hasTaunt = false
        for _, e in ipairs(kit.buff or {}) do if e.kind == 'taunt' then hasTaunt = true end end
        local strike = nil
        for _, e in ipairs(kit.attack or {}) do
            if e.mana and e.mana > 0 and (not strike or e.mana < strike.mana) then strike = e end
        end
        if not hasTaunt and inReach and strike and mana < strike.mana + hm and maxMana >= strike.mana + hm
                and not plan.noPotions and not healthFirst and t - lastManaPotion > 2 and t - lastPotion > 1
                and bagCount(bestPotion(MANA_POTIONS)) > 0 then
            lastManaPotion = t
            pcall(function() lastPotionTried, lastPotionAt = bestPotion(MANA_POTIONS), now(); g_game.useInventoryItemWith(lastPotionTried, player) end)
            st.manaPots, total.manaPots = st.manaPots + 1, total.manaPots + 1
            log('mana ' .. math.floor(100 * mana / maxMana) .. '%: drinking a mana potion for its strikes (no taunt yet)')
        end
    end
    -- taunts, party buffs and damage reduction in a fight, keeping enough mana for a heal
    if g_game.isAttacking() and #(kit.buff or {}) > 0 then
        for _, e in ipairs(kit.buff) do
            if t >= (ready[e.words] or 0) and mana >= e.mana + (kit.heal[1] and kit.heal[1].mana or 0) then
                local want = true
                if plan.fair and (e.kind == 'party_buff' or e.kind == 'dr_party') then -- (rule d) long fights only
                    want = bossy() or longFight()
                elseif e.kind == 'taunt' then
                    local why = tauntWhy(player, t)
                    if why then lastTauntAt = t; return cast(e, 'taunt: ' .. why) end
                    want = false
                elseif e.kind == 'dr_self' then -- only when several monsters are close
                    local n = 0
                    for _, m in ipairs(monsters(player)) do
                        if m.d <= (e.kind == 'taunt' and 1 or 3) then n = n + 1 end   -- Challenge: the 3x3 round it
                    end
                    want = n >= 2 or (e.kind == 'dr_self' and hp < 0.5)
                end
                if want then return cast(e, 'buff') end
            end
        end
    end
    if not g_game.isAttacking() or t - lastAttackCast < 2.1 then return end
    local target = g_game.getAttackingCreature()
    if not target or target:getHealthPercent() <= 0 then return end
    -- (2026-11-26, Jay: "is everyone using all the best spells?") choose like a player: an area spell when two or more
    -- monsters are close, else the strongest single-target spell (its mana cost as the measure) or a free weapon
    -- skill; a character with party heals keeps 35% of its mana for them
    local me = player:getPosition()
    local d = dist(me, target:getPosition())
    local close = 0
    for _, m in ipairs(monsters(player)) do
        if m.d <= 2 then close = close + 1 end
    end
    -- (NR1, 2026-12-21) attack spells also leave the mana for the cheapest self-heal: the Vanguard spent its small pool
    -- on Rending Blow and Heavy Strike, so in the 2026-12-07 pre-check Second Wind was weighed 329 times and never
    -- affordable when it was hurt (57 mana potions drunk while hurt and short of its 30 mana)
    local healMana = (kit.heal[1] and not kit.heal[1].last) and kit.heal[1].mana or 0
    -- (NR16, 2026-12-21) the 35% kept for party heals only when party members are near: alone, the Mystic weighed its
    -- attack spells 8,760 times in an hour and cast 7, its mana held back for a party it did not have
    local partyNear = false
    if #(kit.ally or {}) > 0 then
        for _, c in ipairs(g_map.getSpectators(me, false) or {}) do
            if c:isPlayer() and not c:isLocalPlayer() and isParty(c:getShield()) then partyNear = true end
        end
    end
    -- (2026-12-22) half, and nothing for attacks while a party member is below its heal mark and the heal is waiting
    if partyNear and #hurt > 0 then return end
    local reserve = math.max(partyNear and 0.5 * maxMana or 0, healMana)
    -- (raid Horn Brute, 2026-12-23) the tank of a boss fight keeps the next Rally Cry's mana back and spends the rest
    if step and step['do'] == 'chase' and NightHands and NightHands.VOCN[player:getVocation()] == 'Vanguard' then
        for _, e in ipairs(kit.buff or {}) do
            if e.kind == 'taunt' then reserve = math.max(reserve, healMana + e.mana) end
        end
    end
    local best, bestScore
    for _, list in ipairs({ kit.skills, kit.attack }) do
        for _, e in ipairs(list) do
            local short = (e.range or 1) <= 1
            local tp = target:getPosition()
            local aligned = not e.dir or tp.x == me.x or tp.y == me.y -- a beam or wave only hits along its line
            local ok = t >= (ready[e.words] or 0) and mana >= e.mana and d <= math.max(1, e.range) and aligned
                and (e.mana == 0 or mana - e.mana >= reserve)
            local worth = true                       -- for the report's "never cast" line, below
            if plan.fair and e.mana > 0 then
                -- (lead, 2026-12-25) weighed only when the rotation would want it: Volt Strike and Thorn Strike have a
                -- better spell doing their job, so every night listed them as "never cast" and hid real faults
                local role, _, _, shape = NightHands.role(e.words, player:getVocation(), player:getLevel())
                if role == 'other' or role == '-' then worth = false
                elseif role == 'area' or (role == nil and e.area) then worth = crowdFor(player, shape, target) >= 3
                elseif role == 'big' or role == nil then worth = bossy() or longFight() end
            end
            if plan.fair and worth then NightHands.considered(e) end
            if ok then
                local score = e.mana == 0 and 18 or e.mana
                if short and list == kit.attack then -- waves, bursts and strikes: worth it on a crowd
                    score = close >= 2 and (e.mana + 60) or (d <= 1 and e.mana * 0.5 or -1)
                elseif e.dir then -- a beam or wave lined up on the target from range (P0-23)
                    score = e.mana + 10
                end
                -- (level 28 band run, 2026-12-22: the casters spent 99 and 131 mana a kill, the Vanguard 14, and lost 5,000
                -- to 6,000 gold an hour on mana) one monster gets the cheapest spell, a free skill before any spell, and
                -- none at all once it is nearly dead (its weapon or wand finishes it); the dear spells are for a crowd
                if plan.fair then
                    local role, dpm, cap, shape = NightHands.role(e.words, player:getVocation(), player:getLevel())
                    local big = bossy() or longFight()
                    -- (rule e) under the heal plus a third of the pool: weapon only, but in a boss fight
                    local low = mana - e.mana < healMana + maxMana / 3 and not bossy()
                    if e.mana == 0 then score = 50                            -- a free skill whenever it is ready
                    elseif low then score = -1
                    elseif role == 'area' or (role == nil and e.area) then    -- (rule c) three or more in its shape
                        local n = crowdFor(player, shape, target)
                        score = n >= 3 and (100 + (dpm or 1) * math.min(n, cap or n)) or -1
                    elseif target:getHealthPercent() <= 25 and not big then score = -1   -- the weapon finishes it
                    elseif role == 'everyday' then score = 40                 -- (rule b) on cooldown on one monster
                    elseif role == 'big' or role == nil then score = big and (60 + (dpm or 0)) or -1
                    else score = -1 end                                       -- 'other': a better spell does its job
                end
                if score >= 0 and (not bestScore or score > bestScore) then best, bestScore = e, score end
            end
        end
    end
    if best then
        if (best.range or 1) <= 1 or best.dir then -- face the target, as for a wave
            local a, b = me, target:getPosition()
            local dx, dy = b.x - a.x, b.y - a.y
            g_game.turn(math.abs(dx) > math.abs(dy) and (dx > 0 and East or West) or (dy > 0 and South or North))
        end
        lastAttackCast = t
        return cast(best, 'cast')
    end
end

-- Step out of a boss's warned attack before it lands (Floor 2 second walk, 2026-12-08: a four-Pilot party stood in
-- every boss warning and its casters died in two hits). The server marks the tiles with smoke, but this client cannot
-- read effects off a tile, so the Pilot goes by what the boss yells as it winds up, as a player who reads the chat would
-- (scripts/spirebound/bosses_floor2.lua). WARN_WORDS: words in a warning yell -> how to get clear. Checked by
-- tools/nightrun/head.py dodge_selftest: every Floor 2 boss attack that marks tiles yells one of these first.
local WARN_WORDS = {
    ['lowers its horns at'] = 'charge', ['lowers its crown at'] = 'charge',   -- a charge down a lane at someone
    ['Spread out'] = 'spread',                                                 -- a 3 x 3 stamp round every player
    ['swings its horns'] = 'back',                                             -- a sweep round the boss
    ['Step in behind the ring'] = 'close',                                     -- a ring well away from the boss
    ['stampedes from'] = 'none',                                               -- the herd's rows: no safe spot by words
    ['Gate Hound howls'] = 'ring2',                                            -- (NR4) Floor 1: a ring two tiles round the Hound
    ['opens the sluice'] = 'none',                                             -- (FB1) the Sluice Warden's water rows: their marks come
                                                                               -- as 'pilot marks' and the step off a mark answers them
    ['spits drain sickness at'] = 'leave',                                     -- (FB1) the Drain Matron: the marked climber walks away
}
-- the stamp is laid round wherever each player stands 1.2 s after the yell (F2.bruteStamp), so stepping at once only
-- moves the square: wait for it to be laid, then step out of it before it lands
local DODGE_DELAY = { spread = 1.3 }
-- (NR17, the boss-fight session, 2026-12-24) "stop following" before a side-step also stops the attack on the server, so
-- a tester out of mana stood beside a boss landing nothing after every dodge: the target is set again straight after
-- the step (no chasing while it walks), and the class's chase mode comes back 2 seconds later
-- (NR17 again, 2026-12-24) that stood still on the mark: the server's "target lost" for the stop came back after the
-- new attack, the client then "defended" with chasing on, and the chase undid the step (228 tries on one tile, 13 of
-- 13 charges stood in). So "stop following" is not sent while it attacks: with chasing off the step is walked and the
-- target never drops, as with a player's arrow keys. Nothing turns chasing on again until chaseBackAt.
local chaseBackAt = nil
-- (lead, from the combat session's money page, 2026-12-24: "The container assigned to category Gold is full" 691 times
-- in a night, and the Vanguard kept about 28% of the coins its kills dropped) told the gold container is full, a player
-- changes a full stack of 100 gold coins (or 100 platinum) into one coin of the next kind, one every 2 s
local goldFullAt, goldChangeAt = 0, 0
local function changeCoins()
    if now() - goldFullAt > 20 or now() - goldChangeAt < 2 then return end
    for _, c in pairs(g_game.getContainers()) do
        for _, x in ipairs(c:getItems()) do
            if (x:getId() == 3031 or x:getId() == 3035) and x:getCount() >= 100 and not x:isMultiUse() then
                goldChangeAt = now()
                g_game.use(x)
                log('gold container full: changed 100 ' .. (x:getId() == 3031 and 'gold' or 'platinum') .. ' coins')
                return
            end
        end
    end
    goldFullAt = 0                                   -- nothing left to change
end
-- (lead, from r13b's Bullrun Canyon note, 2026-12-24: a Vanguard drank 40 strong mana potions in six minutes with
-- Challenge) once a minute in a fight, what the mana went on: each spell's casts and mana, and the mana potions drunk
local manaAt, manaBase, potBase = 0, nil, 0
local function manaMinute(player)
    if not plan.fair or not NightHands or now() - manaAt < 60 then return end
    local snap, pots = {}, (total and total.manaPots) or 0
    for w, u in pairs(NightHands.use or {}) do snap[w] = { u.used or 0, u.mana or 0, u.name or w } end
    if manaBase then
        local parts, spent = {}, 0
        for w, v in pairs(snap) do
            local b = manaBase[w] or { 0, 0 }
            if v[2] - b[2] > 0 then
                parts[#parts + 1] = { v[2] - b[2], v[3] .. ' ' .. (v[1] - b[1]) .. 'x ' .. (v[2] - b[2]) }
                spent = spent + v[2] - b[2]
            end
        end
        table.sort(parts, function(a, b) return a[1] > b[1] end)
        local txt = {}
        for i = 1, math.min(5, #parts) do txt[#txt + 1] = parts[i][2] end
        if spent > 0 or pots > potBase then
            log('mana this minute: ' .. spent .. ' spent (' .. (#txt > 0 and table.concat(txt, ', ') or 'nothing') ..
                '); mana potions drunk ' .. (pots - potBase))
        end
    end
    manaAt, manaBase, potBase = now(), snap, pots
end
local function stepAside(player, to)
    local prev = g_game.getAttackingCreature and g_game.getAttackingCreature()
    if not prev then pcall(function() g_game.cancelFollow() end) end
    g_game.setChaseMode(DontChase)
    player:autoWalk(to)
    if prev and prev:getHealthPercent() > 0 then
        chaseBackAt = now() + 2
        log('still on ' .. prev:getName() .. ', no need to attack again after the step aside')
    end
end
local function chaseBack(player)
    if chaseBackAt and now() >= chaseBackAt then
        chaseBackAt = nil
        local cls = NightHands and NightHands.VOCN[player:getVocation()]
        local stand = cls == 'Arcanist' or cls == 'Mystic' or cls == 'Ranger' or plan.ranged or (step and step.stand)
        pcall(function() g_game.setChaseMode(stand and DontChase or ChaseOpponent) end)
    end
end
local dodgeUntil, pendingDodge, pendingStamp = 0, nil, nil   -- a stamp waits apart: a charge yelled meanwhile must not replace it
-- (FW4 rerun, 2026-12-22) the Crowned Aurochs' quake rings (F2.quakeRings): rings 1 to 4 tiles round where the boss
-- stood when it yelled, laid 0.7 s apart, each landing 1 s after it is laid, so ring r lands (r - 1) * 0.7 + 1 s after
-- the yell. "Step in behind the ring": standing on ring D, wait until ring D - 1 has landed, then step onto it before
-- ring D lands; on ring 1, step out to ring 2 at once and back once ring 1 has landed. The old dodge stepped in at once,
-- onto ring D - 1 before it landed: in the second ten-Pilot raid the rings took 37 hits and wiped the raid in 75 s.
local pendingRing = nil
local RING_GAP, RING_WARN = 0.7, 1.0
local function ringPlan(D)
    if D >= 5 then return {} end
    if D <= 1 then return { { at = 0, to = 2 }, { at = RING_WARN + 0.15, to = 1 } } end
    return { { at = (D - 2) * RING_GAP + RING_WARN + 0.1, to = D - 1 } }
end
-- the stamp's squares once laid (where everyone stood when it was laid) and when they land: no later dodge may step back
-- into one before then (round 4, 2026-12-08: a charge yelled half a second after the stamp sent a Sage's second dodge
-- back into the square it had just left; a player sees the red tiles, the client cannot)
local stampSquares, stampUntil = {}, 0

-- BEGIN chargeLane (checked against the server's F2.wideLane by tools/raid_check.py)
-- (FW4 rerun, 2026-12-22) the lane a charge runs, exactly as the server lays it: from the boss, 14 tiles along the
-- nearest of the eight compass steps toward its target (not the straight line through the target), three columns
-- wide. The old guess (within 1.5 tiles of the straight line) missed the lane whenever the target was off a compass
-- line: in the first ten-Pilot raid the dodgers stepped one tile and three Pilots were hit by one charge.
local function chargeStep(from, to)
    local dx = to.x == from.x and 0 or (to.x > from.x and 1 or -1)
    local dy = to.y == from.y and 0 or (to.y > from.y and 1 or -1)
    if dx == 0 and dy == 0 then dy = 1 end
    return dx, dy
end
local function inChargeLane(bp, tp, p, len)
    local dx, dy = chargeStep(bp, tp)
    local sides
    if dx ~= 0 and dy ~= 0 then sides = { { 0, 0 }, { dx, 0 }, { 0, dy } }
    elseif dx ~= 0 then sides = { { 0, 0 }, { 0, -1 }, { 0, 1 } }
    else sides = { { 0, 0 }, { -1, 0 }, { 1, 0 } } end
    for _, o in ipairs(sides) do
        local sx, sy = bp.x + o[1], bp.y + o[2]
        for i = 1, len or 14 do
            if p.x == sx + dx * i and p.y == sy + dy * i then return true end
        end
    end
    return false
end
-- END chargeLane

local function creatureNamed(player, name)                 -- any creature in view (namedInSight only knows players)
    if not name then return nil end
    for _, c in ipairs(g_map.getSpectators(player:getPosition(), false)) do
        if c:getName() == name then return c end
    end
    return nil
end

local function heardWarning(name, text)
    for words, kind in pairs(WARN_WORDS) do
        if text:find(words, 1, true) then
            local target = text:match(words .. ' (.-)!')
            local d = { kind = kind, boss = name, target = target, at = now() }
            if kind == 'spread' then pendingStamp = d elseif kind == 'close' then pendingRing = d else pendingDodge = d end
            return
        end
    end
end

local function ringDodge(player)
    local r = pendingRing
    if not r then return false end
    local me = player:getPosition()
    local function dist(a, b) return math.max(math.abs(a.x - b.x), math.abs(a.y - b.y)) end
    if not r.plan then
        local boss = creatureNamed(player, r.boss)
        local bp = boss and boss:getPosition()
        if not bp or bp.z ~= me.z then pendingRing = nil; return false end
        r.c, r.plan = { x = bp.x, y = bp.y, z = bp.z }, ringPlan(dist(me, bp))
        log('rings warned by ' .. r.boss .. ': on ring ' .. dist(me, bp) .. ', ' .. #r.plan .. ' step(s) planned')
    end
    local nxt = r.plan[1]
    if not nxt then pendingRing = nil; return false end
    if now() - r.at < nxt.at then return true end   -- hold still until the inner ring has landed
    table.remove(r.plan, 1)
    local best, score
    for dx = -2, 2 do
        for dy = -2, 2 do
            local to = { x = me.x + dx, y = me.y + dy, z = me.z }
            local tile = (dx ~= 0 or dy ~= 0) and g_map.getTile(to)
            if tile and tile:isWalkable() and not tile:getTopCreature() and dist(to, r.c) == nxt.to then
                local s = math.max(math.abs(dx), math.abs(dy))
                if not score or s < score then best, score = to, s end
            end
        end
    end
    if best then
        stepAside(player, best)
        dodgeUntil = now() + 0.8
        log('dodging the ring warned by ' .. r.boss .. ': ' .. fmtPos(me) .. ' -> ' .. fmtPos(best) .. ' (ring ' .. nxt.to .. ')')
    end
    if #r.plan == 0 then pendingRing = nil end
    return true
end

local function dodge(player)
    if ringDodge(player) then return true end
    local d = pendingDodge
    if pendingStamp and now() - pendingStamp.at >= DODGE_DELAY.spread then d, pendingStamp = pendingStamp, nil
    elseif d then pendingDodge = nil end
    if not d then return now() < dodgeUntil end
    local wait = DODGE_DELAY[d.kind] or 0
    if d.kind == 'none' or now() - d.at > wait + 1.5 then return false end
    local me = player:getPosition()
    local boss = creatureNamed(player, d.boss)
    local bp = boss and boss:getPosition()
    if bp and bp.z ~= me.z then return false end
    -- the stamp is laid round the player, so a ranged Pilot standing back with the boss off its screen still gets out
    if not bp and d.kind ~= 'spread' then return false end
    local others = {}
    for _, c in ipairs(g_map.getSpectators(me, false)) do
        if c:isPlayer() and c ~= player then others[#others + 1] = c:getPosition() end
    end
    local function dist(a, b) return math.max(math.abs(a.x - b.x), math.abs(a.y - b.y)) end
    local function onLine(p)                  -- in the charge's lane as the server lays it (inChargeLane above)
        local tp = creatureNamed(player, d.target)
        tp = tp and tp:getPosition() or me
        return inChargeLane(bp, tp, p)
    end
    if d.kind == 'charge' and d.target ~= g_game.getCharacterName() and not onLine(me) then return false end
    if d.kind == 'back' and dist(me, bp) > 2 then return false end   -- (bp is known for every kind but the stamp)
    if d.kind == 'close' and dist(me, bp) <= 1 then return false end
    if d.kind == 'ring2' and dist(me, bp) ~= 2 then return false end -- next to it or 3+ away: the howl misses
    if d.kind == 'leave' and d.target ~= g_game.getCharacterName() then return false end   -- only the one it is on walks
    if d.kind == 'spread' then
        stampSquares, stampUntil = { me }, now() + 1.6
        for _, o in ipairs(others) do stampSquares[#stampSquares + 1] = o end
    end
    local best, score
    for dx = -3, 3 do
        for dy = -3, 3 do
            local to = { x = me.x + dx, y = me.y + dy, z = me.z }
            local tile = (dx ~= 0 or dy ~= 0) and g_map.getTile(to)
            if tile and tile:isWalkable() and not tile:getTopCreature() then
                local s = math.max(math.abs(dx), math.abs(dy))             -- a short step is best
                if d.kind == 'charge' and onLine(to) then s = s + 100 end
                if d.kind == 'spread' then
                    if dist(to, me) < 2 then s = s + 100 end
                    for _, o in ipairs(others) do if dist(to, o) < 3 then s = s + 50 end end
                end
                if d.kind == 'back' and dist(to, bp) < 3 then s = s + 100 end
                if d.kind ~= 'spread' and now() < stampUntil then
                    for _, q in ipairs(stampSquares) do if dist(to, q) <= 1 then s = s + 200 end end
                end
                if d.kind == 'close' then s = s + 10 * dist(to, bp) end
                if d.kind == 'ring2' and dist(to, bp) == 2 then s = s + 100 end   -- in, or out, of the ring
                if d.kind == 'leave' then                                        -- (FB1) three tiles from every friend
                    for _, o in ipairs(others) do if dist(to, o) <= 2 then s = s + 100 end end
                end
                if not score or s < score then best, score = to, s end
            end
        end
    end
    if best then
        stepAside(player, best)
        dodgeUntil = now() + 1.5
        log('dodging the ' .. d.kind .. ' warned by ' .. d.boss .. ': ' .. fmtPos(me) .. ' -> ' .. fmtPos(best))
    end
    return true
end

-- (NR4, 2026-12-21) red smoke under your feet: a boss's marked tile (SpireBoss.markTiles: red smoke now, the blow a moment
-- later). The Axe-Lord marks a player's tile every 6 seconds with no yell, which a player sees and steps off; the client
-- reads the effects on its own tile (where the build offers it) and steps to the nearest tile without smoke.
local REDSMOKE = 167
local smokeAt, smokeSeen = 0, 0
-- (the raid session's Axe-Lord fights, 2026-12-22) this build has no tile:getEffects(), so the smoke was never seen and
-- a mark killed the Mystic at 61%: the server tells a Pilot account the marked tiles instead ("pilot marks: x,y,z ...
-- in ms", dev_pilot.lua), standing in for the player's eyes. marks: "x:y:z" -> when that mark has landed.
local marks = {}
local function marked(p)
    local u = p and marks[p.x .. ':' .. p.y .. ':' .. p.z]
    return u ~= nil and now() < u
end
-- (boss mechanics step 5, 2026-12-23) a marked tile can stay harmful after it lands (Ironpurse's caltrops lie 10 s and
-- hurt 30-50 a second), and the marks come only once: a landed mark is kept 12 s more as a tile not to step onto
local LINGER = 12
-- (PL2, 2026-12-24) only for the bosses whose marks do stay: kept for every boss, a Vanguard could not come back to The
-- Unfinished for 12 of every 16 s (296 s for a fight of about 60), and every melee fight with a ring or circle ran long
local STAYS = { ['ironpurse'] = true }
local function lingering(p)
    local u = p and marks[p.x .. ':' .. p.y .. ':' .. p.z]
    if not u or now() < u or now() >= u + LINGER then return false end
    for _, c in ipairs(g_map.getSpectators(p, false) or {}) do
        if c:isMonster() and STAYS[c:getName():lower()] then return true end
    end
    return false
end
-- (boss mechanics, 2026-12-23) "pilot safe: x,y,z ... in ms": the tiles to stand on until the blow lands (the Axe-Lord's
-- Come Closer, the Stair Cut's safe stripe); safe: "x:y:z" -> until when. marksOff: the planted run with both rules off
-- (a { "do": "marks", "off": true } step), which must do clearly worse
local safe, safeUntil, safeAt, marksOff = {}, 0, 0, false
local function heardSafe(text)
    local list, ms = text:match('^pilot safe: (.-) in (%d+)')
    if not list then return false end
    if marksOff then return true end
    local untilT = now() + tonumber(ms) / 1000 + 0.3
    if now() > safeUntil then safe = {} end
    for x, y, z in list:gmatch('(%d+),(%d+),(%d+)') do safe[x .. ':' .. y .. ':' .. z] = untilT end
    safeUntil = math.max(safeUntil, untilT)
    log('safe tiles called (land in ' .. ms .. ' ms)')
    return true
end
local function heardMarks(text)
    local list, ms = text:match('^pilot marks: (.-) in (%d+)')
    if not list then return false end
    if marksOff then return true end
    local untilT, me = now() + tonumber(ms) / 1000 + 0.3, g_game.getLocalPlayer()
    local mine = false
    for x, y, z in list:gmatch('(%d+),(%d+),(%d+)') do
        local p = { x = tonumber(x), y = tonumber(y), z = tonumber(z) }
        marks[x .. ':' .. y .. ':' .. z] = untilT
        local mp = me and me:getPosition()
        if mp and mp.x == p.x and mp.y == p.y and mp.z == p.z then mine = true end
    end
    if mine then smokeAt = 0; log('red smoke under me (a marked tile, lands in ' .. ms .. ' ms)') end
    return true
end
local function smoky(tile)
    local tp = tile and tile:getPosition()
    if marked(tp) then return true end
    local ok, list = pcall(function() return tile:getEffects() end)
    if not ok or not list then return false end
    for _, e in ipairs(list) do
        local ok2, id = pcall(function() return e:getId() end)
        if ok2 and id == REDSMOKE then return true end
    end
    return false
end
local function smokeDodge(player)
    if now() - smokeAt < 0.5 then return true end -- the step is under way
    local me = player:getPosition()
    local here = g_map.getTile(me)
    -- a landed mark under it too, unless safe tiles are called (the Axe-Lord's Come Closer wants it beside him)
    local onOld = lingering(me) and now() > safeUntil
    if not here or not (smoky(here) or onOld) then return now() - smokeAt < 0.8 end
    smokeSeen = smokeSeen + 1
    local best, score
    -- a tile next to you first; further (up to 4, boss mechanics 2026-12-23: a 3x3 cleave and a 5x5 whirl) when the
    -- marks or the party fill the ring round you
    for dx = -4, 4 do
        for dy = -4, 4 do
            local to = { x = me.x + dx, y = me.y + dy, z = me.z }
            local tile = (dx ~= 0 or dy ~= 0) and g_map.getTile(to)
            if tile and tile:isWalkable() and not tile:getTopCreature() and not smoky(tile) then
                local s = math.abs(dx) + math.abs(dy) + 10 * (math.max(math.abs(dx), math.abs(dy)) - 1)
                    + (lingering(to) and (smoky(here) and 40 or 999) or 0)   -- off an old mark: only onto clean ground
                if s < 999 and (not score or s < score) then best, score = to, s end
            end
        end
    end
    if best then
        stepAside(player, best)
        smokeAt = now()
        log('stepping off red smoke (a marked tile): ' .. fmtPos(me) .. ' -> ' .. fmtPos(best) .. ' (' .. smokeSeen .. ' so far)')
        return true
    end
    return false
end

-- (boss mechanics, 2026-12-23) safe tiles called: walk to the nearest free one and stay on it until the blow has landed,
-- still attacking from there (a caster gives up its range); then chase again
local function safeGo(player)
    if now() > safeUntil then
        if safeAt > 0 then
            safeAt = 0
            local cls = NightHands and NightHands.VOCN[player:getVocation()]
            local stand = cls == 'Arcanist' or cls == 'Mystic' or cls == 'Ranger' or plan.ranged
            pcall(function() g_game.setChaseMode(stand and DontChase or ChaseOpponent) end)
        end
        return false
    end
    local me = player:getPosition()
    pcall(function() g_game.setChaseMode(DontChase) end)
    if safe[me.x .. ':' .. me.y .. ':' .. me.z] then return true end -- on one: stay
    if now() - safeAt < 0.6 then return true end                     -- the step is under way
    local best, score
    for k in pairs(safe) do
        local x, y, z = k:match('(%d+):(%d+):(%d+)')
        local to = { x = tonumber(x), y = tonumber(y), z = tonumber(z) }
        local tile = to.z == me.z and g_map.getTile(to)
        if tile and tile:isWalkable() and not tile:getTopCreature() and not marked(to) then
            local d = math.max(math.abs(to.x - me.x), math.abs(to.y - me.y))
            if not score or d < score then best, score = to, d end
        end
    end
    if best then
        safeAt = now()
        stepAside(player, best)
        log('to a safe tile: ' .. fmtPos(me) .. ' -> ' .. fmtPos(best))
    end
    return true
end

-- the planted run's switch: { "do": "marks", "off": true } turns both boss rules off, "off": false back on
function handlers.marks()
    marksOff = step.off and true or false
    marks, safe, safeUntil = {}, {}, 0
    log('boss marks and safe tiles ' .. (marksOff and 'IGNORED (planted run)' or 'answered'))
    nextStep()
end

-- Round 7 (2026-12-08): a Ranger (and a caster) kites, as a real one does. With 2 or more monsters next to it, it steps to a free tile
-- up to 2 away that it has already stood on (so never out of the ground, never towards a post it has not passed),
-- the one farthest from the monsters next to it, then keeps shooting. A Pilot Ranger on Cutthroat Mesa had stood
-- and shot with 6 to 8 Cutthroats on it until its potions ran out.
local visited, kiteAt = {}, 0
local function posKey(p) return p.x .. ':' .. p.y .. ':' .. p.z end
local function kite(player)
    local me = player:getPosition()
    visited[posKey(me)] = true
    local cls = NightHands and NightHands.VOCN[player:getVocation()]
    -- the casters too (round 7: an Arcanist died in Strider Flats with 5 Dust Striders on it, standing to cast)
    if (cls ~= 'Ranger' and cls ~= 'Arcanist' and cls ~= 'Mystic') or now() - kiteAt < 1.5 then return false end
    local adj = {}
    for _, m in ipairs(monsters(player)) do
        if m.d <= 1 then adj[#adj + 1] = m.c:getPosition() end
    end
    if #adj < 2 then return false end
    local best, score
    for dx = -2, 2 do
        for dy = -2, 2 do
            local to = { x = me.x + dx, y = me.y + dy, z = me.z }
            local tile = (dx ~= 0 or dy ~= 0) and visited[posKey(to)] and g_map.getTile(to)
            if tile and tile:isWalkable() and not tile:getTopCreature() and walkSteps(me, to, 6) then
                local s = 99
                for _, a in ipairs(adj) do s = math.min(s, math.max(math.abs(to.x - a.x), math.abs(to.y - a.y))) end
                if s >= 2 and (not score or s > score) then best, score = to, s end
            end
        end
    end
    if not best then return false end
    kiteAt = now()
    g_game.setChaseMode(DontChase)
    player:autoWalk(best)
    st.kites, total.kites = (st.kites or 0) + 1, (total.kites or 0) + 1
    log('kiting: ' .. #adj .. ' next to you, stepping back ' .. fmtPos(me) .. ' -> ' .. fmtPos(best))
    return true
end

tick = function()
    tickEvent = scheduleEvent(tick, TICK)
    local player = g_game.getLocalPlayer()
    if not g_game.isOnline() or not player or not step then return end
    -- a character's first login opens the outfit window; it would cover every screenshot
    if modules.game_outfit and modules.game_outfit.destroy then pcall(modules.game_outfit.destroy) end
    sample(player)
    if plan.fair then
        -- (night run) the kit from the spellbook a player opens, rebuilt every 20 s and after
        -- each level or refusal
        if not plan.noSpells and (not kit or now() - kitAsked > 20) then
            kitAsked = now()
            local old = kit and NightHands.describeKit(kit)
            kit = NightHands.buildKit(player)
            local desc = NightHands.describeKit(kit)
            if desc ~= old then log('fight kit (from the spellbook): ' .. desc) end
        end
        NightHands.gearTick(player, log)
    elseif not plan.noSpells and not kit and not kitGaveUp and now() - kitAsked > 10 then
        kitAsked = now()
        if kitTries < FIGHTKIT_TRIES then
            kitTries = kitTries + 1
            talk('/pilot fightkit')
        else
            kitGaveUp = true
            log('the server did not answer /pilot fightkit: test commands are off here')
        end
    end
    useKit(player)
    eat(player)
    -- (2026-11-26, Jay: "they teleported in, stood there and got slaughtered") whatever the step, a character that
    -- is next to a monster and not fighting fights back, like a player would
    local d = step['do']
    -- (a step with noDefend: gentling The First Saddle's ponies, which bolt at the first blow; proof f2_stable 2026-12-09)
    if d ~= 'walk' and d ~= 'hunt' and d ~= 'assist' and d ~= 'cast' and not g_game.isAttacking() and not plan.noDefend
            and not step.noDefend then
        local list = monsters(player)
        -- never Floor 2's peaceful animals (the Fell Ponies being gentled, the grazing herds): a player leaves them be,
        -- and a blow near a herd makes The First Saddle's ponies bolt (proof f2_stable, 2026-12-09)
        while list[1] and PEACEFUL(list[1].c:getName()) do table.remove(list, 1) end
        if list[1] and list[1].d <= 2 then
            g_game.setChaseMode(chaseBackAt and DontChase or ChaseOpponent)   -- never undo a step aside (NR17)
            g_game.attack(list[1].c)
            log('defending against ' .. list[1].c:getName())
        end
    end
    if now() > safeUntil then chaseBack(player) end
    manaMinute(player)
    if plan.fair then changeCoins() end
    if not plan.noDodge and (dodge(player) or smokeDodge(player) or safeGo(player)) then return end
    -- (Jay, 2026-12-22) no two-step kiting in a fair run: "it can attract the entire spawn"; they stand and fight
    if not plan.noKite and not plan.fair and kite(player) then return end
    local h = handlers[step['do']]
    if not h then
        log('unknown step "' .. tostring(step['do']) .. '"')
        return nextStep()
    end
    h(player)
end

local function onHealthChange(player, health, maxHealth)
    if lastHp and health < lastHp and st then
        st.dmg, total.dmg = st.dmg + (lastHp - health), total.dmg + (lastHp - health)
    end
    lastHp = health
    if health <= 0 and finished and step and step['do'] == 'outlast' then
        log('DEATH at ' .. fmtPos(player:getPosition()) .. ' (after the end, waiting to log out)')
    end
    if health <= 0 and not finished and not diedLive then
        log('DEATH at ' .. fmtPos(player:getPosition()))
        if plan.live then -- (party playtests) a death is part of the game: get up at the temple and carry on
            diedCount, diedLive = diedCount + 1, true
            remember('YOU DIED at ' .. fmtPos(player:getPosition()))
            plan.steps, step = {}, nil
            scheduleEvent(function()
                if modules.game_playerdeath and modules.game_playerdeath.destroyWindows then
                    pcall(modules.game_playerdeath.destroyWindows)
                end
                pcall(function() CharacterList.doLogin() end)
            end, 5000)
        else
            finish('died')
        end
    end
end

-- a drink the game refused: never that potion again (night run 2026-12-09: the server's refusal of a potion for
-- another class or a higher level is spoken by the character ("Only Vanguards and Rangers of level 14 or above may drink
-- this fluid."), not a status line, so the Arcanist kept reaching for its 2 strong health potions, healed nothing and
-- died 37 times with 12 plain ones in the bag)
-- (2026-12-22) only the game's answer to that drink (NightHands.potionRefusal: the drinker's own "Only ... may drink
-- this fluid." or "Sorry, not possible." within 2 seconds); a look at a weapon ("It can only be wielded properly by
-- ...") struck potions off for the whole session before. mine: the line is the character's own speech.
local function potionRefused(text, mine)
    if not lastPotionTried or not NightHands.potionRefusal(text, mine, now() - lastPotionAt) then return false end
    if not mine and bagCount(lastPotionTried) > 0 then return false end -- "Sorry, not possible" means none carried
    return true
end

local function strikePotion(text)
    refusedPotion[lastPotionTried] = now()
    log('potion ' .. tostring(lastPotionTried) .. ' refused: ' .. text .. ' (struck off for ' .. NightHands.REFUSAL_RETRY .. ' s)')
end

local function onText(mode, text)
    if not st then return end
    if text:find('You may not attack this creature') then
        local c = g_game.getAttackingCreature and g_game.getAttackingCreature()
        if c then noAttack[c:getId()] = true; log('not attacking ' .. c:getName() .. ' again: the game refuses') end
        pcall(function() g_game.cancelAttack() end)
    end
    -- (FW4 rerun, 2026-12-22) the server has dropped our target while the client still shows one: the Crowned
    -- Aurochs' charge carries it by teleport, and the first ten-Pilot raid cast a third to a half of its spells into
    -- "You need a target" (the tank 72 times) because the client never attacked again. A player clicks the boss again.
    if text:find('You need a target', 1, true) then
        local c = g_game.getAttackingCreature and g_game.getAttackingCreature()
        local id = c and c:getId()
        st.retargets, total.retargets = (st.retargets or 0) + 1, (total.retargets or 0) + 1
        pcall(function() g_game.cancelAttack() end)
        if id then
            scheduleEvent(function()
                local again = g_map.getCreatureById(id)
                if again and again:getHealthPercent() > 0 and g_game.isOnline() then
                    g_game.attack(again)
                    log('target dropped by the game: attacking ' .. again:getName() .. ' again')
                end
            end, 150)
        end
    end
    if plan.fair and NightHands.onText(text) == 'unlearned' then kit = nil end
    if plan.live then remember(text) end
    if potionRefused(text, false) then
        strikePotion(text)
        -- round 6: a refused drink costs no turn while an untried potion of that kind is left; the next one goes at once
        for _, list in ipairs({ HEALTH_POTIONS, MANA_POTIONS }) do
            if table.contains(list, lastPotionTried) then
                for _, id in ipairs(list) do if not NightHands.potionStillRefused(refusedPotion[id], now()) then lastPotion = 0 end end
            end
        end
    end
    if text:find('^You are full') then
        fullUntil, foodEaten = now() + 240, math.max(0, foodEaten - 1)
    end
    if text:find('category Gold is full') then goldFullAt = now() end
    if heardMarks(text) or heardSafe(text) then return end
    if text:find('^pilot fightkit:') then
        kit = parseKit(text)
        kitTries = 0 -- it answers: later asks (after a level) get their three tries again
        log(string.format('fight kit: %d attack spells, %d heals (%s)', #kit.attack, #kit.heal, text))
        return
    elseif not text:find('^You see ') and (text:find('^pilot: level') or text:find('^You advanced') or text:find('[Mm]astery')
            or text:find('^You are now an?')) then
        if plan.fair then kitAsked = 0 else kit, kitAsked = nil, 0 end -- a new level may unlock spells: ask again
    end
    if text:find('^Loot of') then
        st.kills, total.kills = st.kills + 1, total.kills + 1
        log('loot: ' .. text)
    else -- every server message (quests, stones, levers, doors...) so a route's report shows what the game said
        local who = text:match('due to an attack by an? (.-)%.') or text:match('due to an attack by the (.-)%.')
        local p = who and g_game.getLocalPlayer()
        if p then -- P6: how far away the hit came from (a charge or a thrown attack lands from range)
            local best
            for _, c in ipairs(g_map.getSpectators(p:getPosition(), false)) do
                if c:getName():lower() == who:lower() then
                    local d = math.max(math.abs(c:getPosition().x - p:getPosition().x), math.abs(c:getPosition().y - p:getPosition().y))
                    if not best or d < best then best = d end
                end
            end
            if best then text = text .. string.format(' (from %d tiles)', best) end
        end
        log('message: ' .. text)
        Autopilot.heard = Autopilot.heard or {}
        table.insert(Autopilot.heard, text)
    end
end

-- P6: conditions a monster puts on the Pilot (the bandit's smoke makes you dizzy, the snapper slows you)
local lastStates = 0
local function onStatesChange(player, states, oldStates)
    if not st or not PlayerStates then return end
    for name, bitv in pairs({ dizzy = PlayerStates.Drunk, slowed = PlayerStates.Paralyze }) do
        if bitv and bit.band(states, bitv) > 0 and bit.band(oldStates or lastStates, bitv) == 0 then
            log('state: you are ' .. name)
        end
    end
    lastStates = states
end

-- P6: an invisible monster leaves the map for players who can't see it: one close by that vanishes alive burrowed
local function onDisappear(creature)
    if not st or not creature:isMonster() or creature:getHealthPercent() <= 0 then return end
    local p = g_game.getLocalPlayer()
    local a, b = p and p:getPosition(), creature:getPosition()
    if a and b and a.z == b.z and math.max(math.abs(a.x - b.x), math.abs(a.y - b.y)) <= 3 then
        log('trick: ' .. creature:getName() .. ' vanished beside you (' .. creature:getHealthPercent() .. '% health)')
    end
end

-- P6: a monster that goes invisible (the mole burrows) gets an empty outfit
local function onOutfitChange(creature, outfit, oldOutfit)
    if not st or not creature:isMonster() then return end
    if outfit and outfit.type == 0 and (not outfit.auxType or outfit.auxType == 0) and oldOutfit and oldOutfit.type ~= 0 then
        log('trick: ' .. creature:getName() .. ' vanished (invisible)')
    end
end

-- what NPCs say back (NPC tests)
local function onTalk(name, level, mode, text)
    if not st then return end
    if plan.live then remember(name .. ': ' .. text) end
    if name == g_game.getCharacterName() and potionRefused(text, true) then
        strikePotion(text)
        lastPotion = 0                                   -- the next potion of the kind goes at once
    end
    -- (Jay, 2026-12-24) the Vanguard's taunt is Challenge ("exeta res", the 3x3 round it); Rally Cry is a party haste
    -- now, still heard in case a server predates the change
    local said = text:lower()
    if said == 'exeta res' or said == 'rally cry' then rallyHeard[name] = now() end
    if mode == MessageModes.NpcFrom or mode == MessageModes.NpcFromStartBlock then
        log('npc ' .. name .. ': ' .. text)
    elseif name ~= g_game.getCharacterName() then
        log('talk (' .. tostring(mode) .. ') ' .. name .. ': ' .. text) -- monster tricks announce themselves (P6)
        if not plan.noDodge then heardWarning(name, text) end
    end
end

local function onGameStart()
    log('in game as ' .. plan.character)
    if diedLive then remember('back in the game after dying') end
    if reconnecting then remember('back in the game after a disconnect') end
    reconnecting = false
    diedLive = false
    kitTries, kitGaveUp = 0, false -- a new login (perhaps on another server) asks again, three times at most
    lastHp = g_game.getLocalPlayer() and g_game.getLocalPlayer():getHealth()
    scheduleEvent(function()
        idx, step, total = 0, nil, newStats()
        nextStep()
        tickEvent = scheduleEvent(tick, TICK)
    end, 2500)
end

local login -- (defined below; onGameEnd logs back in after a server restart)
local function onGameEnd()
    if diedLive then return end -- (live) the death window logs back in
    if charlistPending and not finished then
        charlistPending = false
        scheduleEvent(readCharlist, 4000)   -- the refreshed list arrives about half a second after the logout
        return
    end
    if not finished and plan.live then -- (live) a server restart: keep trying to log back in
        log('left the game unexpectedly: logging back in')
        remember('disconnected from the server: logging back in')
        reconnecting, plan.steps, step, loginEvent = true, {}, nil, nil
        scheduleEvent(function() login(0) end, 10000)
    elseif not finished then
        log('left the game unexpectedly')
        finish('disconnected')
    end
end

-- log in like a player: fill the login window, then pick the character from the list
local loginShotTaken = false
login = function(tries)
    tries = tries or 0
    if tries > 120 and plan.live and reconnecting then -- the server is still down: try again in a while
        loginEvent = nil
        for _, w in ipairs(rootWidget:getChildren()) do
            pcall(function() if w:getStyleName() == 'MessageBox' or w:getId() == 'errorBox' then w:destroy() end end)
        end
        scheduleEvent(function() login(0) end, 15000)
        return
    end
    if tries > 120 then
        log('could not log in (no login window or character list)')
        return finish('login failed')
    end
    local chars = rootWidget:recursiveGetChildById('charactersWindow')
    if chars and chars:isVisible() then
        local list = chars:getChildById('characters')
        for _, w in ipairs(list and list:getChildren() or {}) do
            if w.characterName == plan.character then
                list:focusChild(w)
                log('picked character ' .. plan.character)
                CharacterList.doLogin()
                if reconnecting then -- (live) the server may still be starting: try again if this login went nowhere
                    scheduleEvent(function()
                        if not g_game.isOnline() and reconnecting then
                            loginEvent = nil
                            for _, w in ipairs(rootWidget:getChildren()) do
                                pcall(function() if w:getStyleName() == 'MessageBox' then w:destroy() end end)
                            end
                            login(0)
                        end
                    end, 20000)
                end
                return
            end
        end
        log('character "' .. plan.character .. '" is not on this account')
        return finish('no such character')
    end
    local eg = rootWidget:recursiveGetChildById('enterGame')
    if eg and eg:isVisible() and plan.loginShot and not loginShotTaken then
        -- "loginShot": true in the run file: a picture of the login window as a player sees it (G5)
        loginShotTaken = true
        scheduleEvent(function()
            g_app.doScreenshot('autopilot_login.png')
            log('screenshot autopilot_login.png (the login window)')
        end, 1500)
        scheduleEvent(function() login(tries + 1) end, 3000)
        return
    end
    if eg and eg:isVisible() and not loginEvent then
        eg:getChildById('accountNameTextEdit'):setText(plan.account)
        eg:getChildById('accountPasswordTextEdit'):setText(plan.password)
        loginEvent = true
        log('logging in')
        EnterGame.doLogin()
    end
    scheduleEvent(function() login(tries + 1) end, 500)
end

function Autopilot.init()
    if not g_resources.fileExists(RUN) then return end
    local ok, p = pcall(json.decode, g_resources.readFileContents(RUN))
    lines, t0 = {}, now()
    if not ok or type(p) ~= 'table' or type(p.steps) ~= 'table' then
        log('bad run file: ' .. tostring(p))
        return
    end
    plan = p
    if plan.fair then
        NightHands.loadPrices(); plan.home = false
        -- (night run) keep the window off Jay's screen: moved past the desktop's edge, still drawing, so the
        -- watchdog's pictures still come out (a minimised client stops drawing)
        if plan.hide ~= false then
            pcall(function() g_window.resize({ width = 640, height = 480 }) end)
            pcall(function() g_window.move({ x = -3000, y = 40 }) end)
        end
    end
    if p.log then LOG = '/' .. p.log end -- two clients at once (PvP tests) each keep their own log
    if p.tag then -- several live clients at once (claude_play --as): each has its own command and state files
        CMD, STATE = '/autopilot_cmd_' .. p.tag .. '.json', '/autopilot_state_' .. p.tag .. '.json'
    end
    -- with vertical sync on, Windows stalls the client while its window is hidden behind others; a test run must
    -- keep going in the background
    pcall(function() g_window.setVerticalSync(false) end)
    pcall(function() g_app.setMaxFps(fpsCap()) end)
    if plan.fair then pcall(function() g_sounds.setAudioEnabled(false) end) end
    log('autopilot run "' .. (plan.name or '?') .. '": ' .. #plan.steps .. ' steps; log folder ' .. g_resources.getWriteDir())
    connect(g_game, { onGameStart = onGameStart, onGameEnd = onGameEnd, onTextMessage = onText, onTalk = onTalk,
        onOpenNpcTrade = onOpenTrade, onModalDialog = onModal, onEditText = onBook })
    connect(LocalPlayer, { onHealthChange = onHealthChange, onStatesChange = onStatesChange })
    connect(Creature, { onOutfitChange = onOutfitChange, onDisappear = onDisappear })
    scheduleEvent(function() login(0) end, 2000)
end

function Autopilot.terminate()
    if not plan then return end
    disconnect(g_game, { onGameStart = onGameStart, onGameEnd = onGameEnd, onTextMessage = onText, onTalk = onTalk,
        onOpenNpcTrade = onOpenTrade, onModalDialog = onModal, onEditText = onBook })
    disconnect(LocalPlayer, { onHealthChange = onHealthChange, onStatesChange = onStatesChange })
    disconnect(Creature, { onOutfitChange = onOutfitChange, onDisappear = onDisappear })
    if tickEvent then removeEvent(tickEvent) end
end
