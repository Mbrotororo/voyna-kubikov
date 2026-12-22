--!native
--!strict
-- Набор для сборки техники и оружия из кубиков: коробки, цилиндры, зеркало, камуфляж.
-- Оси: x ширина, y вверх, z длина. Перед у z = 0 (в мире это -Z). Диапазоны включают оба конца.
local Vox = require(script.Parent.Vox)
local Kit = {}
Kit.__index = Kit
Kit.CELL = 0.357 -- кубик техники, 10 см
Kit.CORE = 63 -- нутро: видно только в пробоине

export type Kit = typeof(setmetatable({} :: { b: Vox.Body, nx: number, ny: number, nz: number }, Kit))
export type Paint = { c: Color3, m: Enum.Material?, t: number?, r: number?, v: string? }
export type Part = { name: string, b: Vox.Body, at: Vector3, pivot: Vector3, parent: string? } -- at: угол сетки, pivot: ось поворота, всё в кубиках от точки под центром машины
export type Spec = { id: string, cell: number, pal: { [number]: Paint }, parts: { Part } }

function Kit.new(nx: number, ny: number, nz: number): Kit
	return setmetatable({ b = Vox.new(nx, ny, nz, false), nx = nx, ny = ny, nz = nz }, Kit)
end

function Kit.get(k: Kit, x: number, y: number, z: number): number return Vox.get(k.b, x, y, z) end

function Kit.box(k: Kit, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, m: number)
	Vox.fill(k.b, x0, y0, z0, x1, y1, z1, m)
end
-- коробка и её отражение слева направо
function Kit.pair(k: Kit, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, m: number)
	Vox.fill(k.b, x0, y0, z0, x1, y1, z1, m)
	Vox.fill(k.b, k.nx - 1 - x1, y0, z0, k.nx - 1 - x0, y1, z1, m)
end

-- fn(x, y, z, что там сейчас) -> материал или nil (не трогать)
function Kit.each(k: Kit, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, fn: (number, number, number, number) -> number?)
	for y = math.max(y0, 0), math.min(y1, k.ny - 1) do
		for z = math.max(z0, 0), math.min(z1, k.nz - 1) do
			for x = math.max(x0, 0), math.min(x1, k.nx - 1) do
				local o = Vox.get(k.b, x, y, z)
				local m = fn(x, y, z, o)
				if m and m ~= o then Vox.fill(k.b, x, y, z, x, y, z, m) end
			end
		end
	end
end
-- то же, но сразу с отражением: fn зовётся для левой половины
function Kit.eachPair(k: Kit, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, fn: (number, number, number, number) -> number?)
	k:each(x0, x1, y0, y1, z0, z1, function(x, y, z, o)
		local m = fn(x, y, z, o)
		if m then local q = k.nx - 1 - x Vox.fill(k.b, q, y, z, q, y, z, m) end
		return m
	end)
end

-- цилиндры: центр в кубиках (4.5 = середина пятого кубика)
function Kit.cylX(k: Kit, cy: number, cz: number, r: number, x0: number, x1: number, m: number)
	k:each(x0, x1, math.floor(cy - r), math.ceil(cy + r), math.floor(cz - r), math.ceil(cz + r), function(_, y, z)
		return (y + 0.5 - cy) ^ 2 + (z + 0.5 - cz) ^ 2 <= r * r and m or nil
	end)
end
function Kit.cylY(k: Kit, cx: number, cz: number, r: number, y0: number, y1: number, m: number)
	k:each(math.floor(cx - r), math.ceil(cx + r), y0, y1, math.floor(cz - r), math.ceil(cz + r), function(x, _, z)
		return (x + 0.5 - cx) ^ 2 + (z + 0.5 - cz) ^ 2 <= r * r and m or nil
	end)
end
function Kit.cylZ(k: Kit, cx: number, cy: number, r: number, z0: number, z1: number, m: number)
	k:each(math.floor(cx - r), math.ceil(cx + r), math.floor(cy - r), math.ceil(cy + r), z0, z1, function(x, y)
		return (x + 0.5 - cx) ^ 2 + (y + 0.5 - cy) ^ 2 <= r * r and m or nil
	end)
end

-- снаружи ли кубик: хоть одна грань открыта
function Kit.open(k: Kit, x: number, y: number, z: number): boolean
	local b = k.b
	return Vox.get(b, x - 1, y, z) == 0 or Vox.get(b, x + 1, y, z) == 0 or Vox.get(b, x, y - 1, z) == 0
		or Vox.get(b, x, y + 1, z) == 0 or Vox.get(b, x, y, z - 1) == 0 or Vox.get(b, x, y, z + 1) == 0
end

-- плавный шум 0..1 для пятен
local function noise(x: number, y: number, z: number, seed: number): number
	return math.clamp(math.noise(x + seed * 7.13, y + seed * 3.1, z - seed * 5.7) + 0.5, 0, 1)
end
Kit.noise = noise

-- камуфляж: map[материал] = { тёмный, светлый }; size размер пятна в кубиках; grid ступенька края
function Kit.camo(k: Kit, map: { [number]: { number } }, size: number, seed: number, ox: number?, oy: number?, oz: number?)
	local dx, dy, dz = ox or 0, oy or 0, oz or 0
	k:each(0, k.nx - 1, 0, k.ny - 1, 0, k.nz - 1, function(x, y, z, o)
		local to = map[o]
		if not to then return nil end
		local X, Y, Z = (x + dx) // 2 * 2 / size, (y + dy) // 2 * 2 / size, (z + dz) // 2 * 2 / size
		local n = noise(X, Y * 0.8, Z, seed)
		if n < 0.37 then return to[1] end
		if n > 0.68 then return to[2] end
		return nil
	end)
end

-- в конце сборки: всё, что не видно снаружи, становится нутром (меньше блоков на экране)
function Kit.done(k: Kit): Vox.Body
	local list = {}
	k:each(0, k.nx - 1, 0, k.ny - 1, 0, k.nz - 1, function(x, y, z, o)
		if o ~= 0 and not k:open(x, y, z) then table.insert(list, x + k.nx * (z + k.nz * y)) end
		return nil
	end)
	for _, i in list do buffer.writeu8(k.b.v, i, Kit.CORE) end
	return k.b
end

return Kit
