-- The boss glow (roadmap FB8, DESIGN.md 3.2): the server marks a weapon with the item shader "Spirebound Glow" when its
-- holder fought at a floor boss's first fall (server/data-spirebound/scripts/spirebound/first_kill.lua). This module
-- registers that shader so the client can draw it: a slow gold rim round the weapon and a faint warm sheen on it.
local NAME = 'Spirebound Glow'

function init()
    if not g_shaders or not g_shaders.createFragmentShader then
        return
    end
    g_shaders.createFragmentShader(NAME, 'shaders/boss_glow.frag', false)
    if g_shaders.setupItemShader then
        g_shaders.setupItemShader(NAME)
    end
end

function terminate()
end
