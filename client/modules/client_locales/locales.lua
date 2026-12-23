dofile 'neededtranslations'

-- Spirebound: this file replaces OTClient's own language picker (client/modules/client_locales in the repository).
-- Only the languages the game is translated into are offered, in this order; the choice is also told to the game
-- server (its own messages, the Journal and NPC talk: lib/spirebound/i18n.lua), so a player picks once.
local OFFERED = { 'en', 'pt', 'es' }
local SERVER_OPCODE = 210 -- SpireClient.OPCODE

-- private variables
local defaultLocaleName = 'en'
local installedLocales
local currentLocale

function sendLocale(localeName)
    local protocolGame = g_game.getProtocolGame()
    if protocolGame then
        protocolGame:sendExtendedOpcode(ExtendedIds.Locale, localeName)
        return true
    end
    return false
end

-- tell the game server which language this client uses. picked: the player has just chosen it in the picker (the
-- server then takes it; otherwise it is only used for a character that has never chosen a language)
function tellServer(picked)
    local protocolGame = g_game.getProtocolGame()
    if not protocolGame or not currentLocale or not protocolGame.sendExtendedJSONOpcode then
        return false
    end
    protocolGame:sendExtendedJSONOpcode(SERVER_OPCODE, { t = 'lang', lang = currentLocale.name, picked = picked and 1 or 0 })
    return true
end

function createWindow()
    if localesWindow then
        return
    end
    localesWindow = g_ui.displayUI('locales')
    local localesPanel = localesWindow:getChildById('localesPanel')
    local count = 0
    for _, name in ipairs(OFFERED) do
        local locale = installedLocales[name]
        if locale then
            local widget = g_ui.createWidget('LocalesButton', localesPanel)
            widget:getChildById('flag'):setImageSource('/images/flags/' .. name .. '')
            widget:getChildById('name'):setText(locale.languageName)
            widget.onClick = function()
                selectFirstLocale(name)
            end
            count = count + 1
        end
    end
    localesPanel:setWidth(96 * count + 40 * math.max(0, count - 1))

    addEvent(function()
        addEvent(function()
            localesWindow:raise()
            localesWindow:focus()
        end)
    end)
end

function selectFirstLocale(name)
    if localesWindow then
        localesWindow:destroy()
        localesWindow = nil
    end
    local changed = setLocale(name)
    g_settings.set('localeTellServer', true) -- (kept through the reload below and until the next login)
    if g_game.isOnline() and tellServer(true) then
        g_settings.set('localeTellServer', false)
    end
    if changed then
        g_modules.reloadModules()
    end
end

-- hooked functions
function onGameStart()
    sendLocale(currentLocale.name)
    if tellServer(g_settings.getBoolean('localeTellServer', false)) then
        g_settings.set('localeTellServer', false)
    end
end

-- a test client (the autopilot's run file is there) never shows the picker, unless its plan asks to see it
local function testClient()
    local ok, text = pcall(function() return g_resources.readFileContents('/modules/game_autopilot/run.json') end)
    if not ok or not text then
        return false, false
    end
    return true, text:find('"showLanguage"%s*:%s*true') ~= nil
end

function onExtendedLocales(protocol, opcode, buffer)
    local locale = installedLocales[buffer]
    if locale and setLocale(locale.name) then
        g_modules.reloadModules()
    end
end

-- public functions
function init()
    installedLocales = {}

    installLocales('/locales')

    local userLocaleName = g_settings.get('locale', 'false')
    if userLocaleName ~= 'false' and setLocale(userLocaleName) then
        pdebug('Using configured locale: ' .. userLocaleName)
    else
        setLocale(defaultLocaleName)
        local test, show = testClient()
        if test and not show then
            pdebug('Test client: language picker skipped (English).')
        elseif g_app.hasUpdater() then
            connect(g_app, {
                onUpdateFinished = createWindow,
            })
        else
            connect(g_app, {
                onRun = createWindow,
            })
        end
    end

    ProtocolGame.registerExtendedOpcode(ExtendedIds.Locale, onExtendedLocales)
    connect(g_game, {
        onGameStart = onGameStart
    })
end

function terminate()
    installedLocales = nil
    currentLocale = nil

    ProtocolGame.unregisterExtendedOpcode(ExtendedIds.Locale)
    if g_app.hasUpdater() then
        disconnect(g_app, {
            onUpdateFinished = createWindow,
        })
    else
        disconnect(g_app, {
            onRun = createWindow,
        })
    end
    disconnect(g_game, {
        onGameStart = onGameStart
    })
end

function generateNewTranslationTable(localename)
    local locale = installedLocales[localename]
    for _i, k in pairs(neededTranslations) do
        local trans = locale.translation[k]
        k = k:gsub('\n', '\\n')
        k = k:gsub('\t', '\\t')
        k = k:gsub('\"', '\\\"')
        if trans then
            trans = trans:gsub('\n', '\\n')
            trans = trans:gsub('\t', '\\t')
            trans = trans:gsub('\"', '\\\"')
        end
        if not trans then
            print('    ["' .. k .. '"]' .. ' = false,')
        else
            print('    ["' .. k .. '"]' .. ' = "' .. trans .. '",')
        end
    end
end

function installLocale(locale)
    if not locale or not locale.name then
        error('Unable to install locale.')
    end

    if not table.find(OFFERED, locale.name) then
        return -- (Spirebound) the game has no translation for it
    end

    if locale.name ~= defaultLocaleName then
        local updatesNamesMissing = {}
        for _, k in pairs(neededTranslations) do
            if locale.translation[k] == nil then
                updatesNamesMissing[#updatesNamesMissing + 1] = k
            end
        end

        if #updatesNamesMissing > 0 then
            pdebug('Locale \'' .. locale.name .. '\' is missing ' .. #updatesNamesMissing .. ' translations.')
            for _, name in pairs(updatesNamesMissing) do
                pdebug('["' .. name .. '"] = \"\",')
            end
        end
    end

    local installedLocale = installedLocales[locale.name]
    if installedLocale then
        for word, translation in pairs(locale.translation) do
            installedLocale.translation[word] = translation
        end
    else
        installedLocales[locale.name] = locale
    end
end

function installLocales(directory)
    dofiles(directory)
end

function setLocale(name)
    local locale = installedLocales[name]
    if locale == currentLocale then
        g_settings.set('locale', name)
        return
    end
    if not locale then
        pwarning('Locale ' .. name .. ' does not exist.')
        return false
    end
    if currentLocale then
        sendLocale(locale.name)
    end
    currentLocale = locale
    g_settings.set('locale', name)
    if onLocaleChanged then
        onLocaleChanged(name)
    end
    return true
end

function getInstalledLocales()
    return installedLocales
end

function getCurrentLocale()
    return currentLocale
end

-- global function used to translate texts
function _G.tr(text, ...)
    if currentLocale then
        if tonumber(text) and currentLocale.formatNumbers then
            local number = tostring(text):split('.')
            local out = ''
            local reverseNumber = number[1]:reverse()
            for i = 1, #reverseNumber do
                out = out .. reverseNumber:sub(i, i)
                if i % 3 == 0 and i ~= #number then
                    out = out .. currentLocale.thousandsSeperator
                end
            end

            if number[2] then
                out = number[2] .. currentLocale.decimalSeperator .. out
            end
            return out:reverse()
        elseif tostring(text) then
            local translation = currentLocale.translation[text]
            if not translation then
                if translation == nil then
                    if currentLocale.name ~= defaultLocaleName then
                        pdebug('Unable to translate: \"' .. text .. '\"')
                    end
                end
                translation = text
            end
            return string.format(translation, ...)
        end
    end
    return text
end
