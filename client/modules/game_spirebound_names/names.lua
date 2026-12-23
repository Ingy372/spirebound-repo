-- Our names for our items (2026-12-23: the Millcross Stew Pot showed in the client as Tibia's "valuable vase").
-- The server sends an item's id only; the client looks the name up in Tibia's own item table for the Cyclopedia, the
-- market, the stash and the action bar. Every one of them asks through Item:getName / Item:getMarketData or the same on
-- ThingType, so this module wraps those four once and answers with our name from SpireNames.NAMES
-- (names_data.lua, written by tools/gen_client_names.py, which the boot test checks). Look still shows the server's own
-- text, which already names the single item.

SpireNames = SpireNames or {}

local function wrap(class)
	if type(class) ~= "table" or rawget(class, "__spireNames") then
		return
	end
	local getMarketData, getName = class.getMarketData, class.getName
	if getMarketData then
		class.getMarketData = function(self, ...)
			local md = getMarketData(self, ...)
			local ours = SpireNames.NAMES[self:getId()]
			if ours and type(md) == "table" then
				md.name = ours
			end
			return md
		end
	end
	if getName then
		class.getName = function(self, ...)
			return SpireNames.NAMES[self:getId()] or getName(self, ...)
		end
	end
	rawset(class, "__spireNames", { getMarketData = getMarketData, getName = getName })
end

local function unwrap(class)
	local orig = type(class) == "table" and rawget(class, "__spireNames")
	if orig then
		class.getMarketData, class.getName = orig.getMarketData, orig.getName
		rawset(class, "__spireNames", nil)
	end
end

function init()
	wrap(Item)
	wrap(ThingType)
end

function terminate()
	unwrap(Item)
	unwrap(ThingType)
end
