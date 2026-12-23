--!native
-- Мир, разбитый на квадраты: что стоит рядом с точкой, без перебора всей карты.
local Grid = {}
Grid.__index = Grid
local CELL = 128
Grid.CELL = CELL
local floor = math.floor

function Grid.new() return setmetatable({ bins = {}, where = {} }, Grid) end

function Grid.add(g, id: number, x0: number, z0: number, x1: number, z1: number)
	Grid.remove(g, id)
	local keys = {}
	for ix = floor(x0 / CELL), floor(x1 / CELL) do
		for iz = floor(z0 / CELL), floor(z1 / CELL) do
			local k = (ix + 1024) * 2048 + iz + 1024
			local b = g.bins[k]
			if not b then b = {} g.bins[k] = b end
			b[id] = true
			table.insert(keys, k)
		end
	end
	g.where[id] = keys
end

function Grid.remove(g, id: number)
	local keys = g.where[id]
	if not keys then return end
	for _, k in keys do
		local b = g.bins[k]
		if b then b[id] = nil if next(b) == nil then g.bins[k] = nil end end
	end
	g.where[id] = nil
end

-- номера по возрастанию
function Grid.near(g, x0: number, z0: number, x1: number, z1: number): { number }
	local got, list = {}, {}
	for ix = floor(x0 / CELL), floor(x1 / CELL) do
		for iz = floor(z0 / CELL), floor(z1 / CELL) do
			local b = g.bins[(ix + 1024) * 2048 + iz + 1024]
			if b then for id in b do if not got[id] then got[id] = true table.insert(list, id) end end end
		end
	end
	table.sort(list)
	return list
end

-- квадраты вдоль луча: visit(ix, iz, t выхода из квадрата) возвращает true, чтобы остановиться
function Grid.walk(x: number, z: number, dx: number, dz: number, dist: number, size: number, visit: (number, number, number) -> boolean?)
	local ix, iz = floor(x / size), floor(z / size)
	local sx, sz = dx > 0 and 1 or -1, dz > 0 and 1 or -1
	local tx = dx ~= 0 and ((ix + (dx > 0 and 1 or 0)) * size - x) / dx or math.huge
	local tz = dz ~= 0 and ((iz + (dz > 0 and 1 or 0)) * size - z) / dz or math.huge
	local ax = dx ~= 0 and size / math.abs(dx) or math.huge
	local az = dz ~= 0 and size / math.abs(dz) or math.huge
	while true do
		local out = math.min(tx, tz)
		if visit(ix, iz, out) or out >= dist then return end
		if tx < tz then ix += sx tx += ax else iz += sz tz += az end
	end
end

return Grid
