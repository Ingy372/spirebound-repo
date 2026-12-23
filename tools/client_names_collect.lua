-- Reads the server's data files with a stand-in for the engine and prints every custom item that has its own
-- name on a borrowed client id, one "id<TAB>name<TAB>source" line each. Run by tools/gen_client_names.py with a
-- plain Lua 5.1 (no game needed). arg[1] = the datapack folder.
local root = arg[1]

-- a stand-in engine: every unknown global is a table that can be called, indexed and compared
local stub
stub = setmetatable({}, {
	__call = function() return stub end,
	__index = function() return stub end,
	__newindex = function() end,
	__concat = function() return "" end,
	__unm = function() return 0 end,
	__add = function() return 0 end, __sub = function() return 0 end, __mul = function() return 0 end, __div = function() return 0 end,
	__lt = function() return false end, __le = function() return false end,
	__len = function() return 0 end,
})
-- our own tables (Spire...) spring up as real, empty tables, so a file's data lands in them; anything they lack is the stand-in
setmetatable(_G, { __index = function(_, k)
	if type(k) == "string" and k:find("^Spire") then
		local t = setmetatable({}, { __index = function() return stub end })
		rawset(_G, k, t)
		return t
	end
	return stub
end })
DATA_DIRECTORY = root
CONST_SLOT_FEET, CONST_SLOT_NECKLACE, CONST_SLOT_RING = 8, 2, 9
os.getenv = function() return nil end

local function load(rel)
	local f = io.open(root .. "/" .. rel, "r")
	if not f then
		io.stderr:write("missing " .. rel .. "\n")
		return
	end
	local src = f:read("*a")
	f:close()
	local chunk, err = loadstring(src, "@" .. rel)
	if not chunk then
		io.stderr:write("cannot read " .. rel .. ": " .. tostring(err) .. "\n")
		return
	end
	local ok, e = pcall(chunk)
	if not ok then
		io.stderr:write("while loading " .. rel .. ": " .. tostring(e) .. "\n")
	end
end

-- the files that hold named custom items (data only at load time; their functions are never called)
for _, rel in ipairs({
	"lib/spirebound/auras.lua", "lib/spirebound/floor2_secrets.lua", "scripts/spirebound/reward_data.lua",
	"lib/spirebound/first_climb.lua", "lib/spirebound/highrest.lua", "lib/spirebound/offhand.lua",
	"lib/spirebound/gear_data.lua", "lib/spirebound/depth_data.lua", "lib/spirebound/arbiter_workshop.lua",
}) do
	load(rel)
end

local function emit(id, name, source)
	if type(id) == "number" and type(name) == "string" and name ~= "" then
		print(string.format("%d\t%s\t%s", id, name, source))
	end
end

local function rows(t, source, idKey, nameKey)
	if type(t) ~= "table" or t == stub then
		return
	end
	for _, r in pairs(t) do
		if type(r) == "table" then
			emit(r[idKey or "item"], r[nameKey or "name"], source)
		end
	end
end

rows(rawget(_G, "SpireKeepsakes") and SpireKeepsakes.LIST, "keepsake")
local RD = rawget(_G, "SpireRewardData")
if RD then
	rows(RD.items, "boss reward")
	rows(RD.keepsakes, "keepsake")
end
local FC = rawget(_G, "SpireFirstClimb")
if FC then
	rows(FC.RECORDS, "First Climb record")
	rows(FC.ITEMS, "First Climb item", "id")
end
local HR = rawget(_G, "SpireHighrest") or rawget(_G, "HR")
if HR and HR ~= stub then
	rows(HR.RECORDS, "Highlands record")
	rows(HR.ITEMS, "Highlands item", "id")
end
local OH = rawget(_G, "SpireOffhand")
if OH then
	for _, b in pairs(OH.BLADES or {}) do
		if type(b) == "table" then
			emit(OH.BASE, b.name, "off-hand blade")
		end
	end
end
local GD = rawget(_G, "SpireGearData")
if GD then
	rows(GD.secretGear, "secret gear", "base")
end
local DD = rawget(_G, "SpireDepthData")
if DD then
	rows(rawget(DD, "cooking") and DD.cooking.dishes, "dish")
end
