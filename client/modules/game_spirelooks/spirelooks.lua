-- Worn looks (SH4, 2026-12-26): an aura sent as a plain effect stays on the tile when its wearer walks off (seen on the
-- first film of the snow aura). The server attaches a look to the character instead (creature:attachEffectById), and this
-- list tells the client which of our effects each number is. The number is the effect's own number, so there is one
-- list of numbers and not two. A look whose art is not in this client is left out.
--   at = { x, y }: moved by that many game pixels; top: drawn over the wearer, not under
local LOOKS = {
  { id = 712, name = 'Aura of drifting snow', top = true }, -- staged for filming only: a 700 number is never installed
}

-- true when this client's art holds that effect
local function hasArt(id)
  local ok, thing = pcall(function() return g_things.getThingType(id, ThingCategoryEffect) end)
  return ok and thing ~= nil and thing:getId() == id
end

local function register()
  local manager = modules.game_attachedeffects and modules.game_attachedeffects.AttachedEffectManager
  if not manager then
    g_logger.warning('spirelooks: the attached effects module is not loaded, worn looks are off')
    return
  end
  for _, look in ipairs(LOOKS) do
    if not manager.get(look.id) and hasArt(look.id) then
      local at = look.at or { 0, 0 }
      manager.register(look.id, look.name, look.id, ThingCategoryEffect, { offset = { at[1], at[2], look.top == true } })
    end
  end
end

function init()
  connect(g_game, { onEnterGame = register, onGameStart = register })
  if g_game.isOnline() then register() end
end

function terminate()
  disconnect(g_game, { onEnterGame = register, onGameStart = register })
end
