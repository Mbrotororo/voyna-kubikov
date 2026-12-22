--!native
--!strict
-- Набор для сборки техники и оружия из кубиков: коробки, цилиндры, зеркало, камуфляж.
-- Оси: x ширина, y вверх, z длина. Перед у z = 0 (в мире это -Z). Диапазоны включают оба конца.
local Vox = require(script.Parent.Vox)
local Kit = {}
Kit.__index = Kit
Kit.CELL = 0.357 -- кубик техники, 10 см
Kit.CORE = 63 -- нутро: видно только в пробоине

export type Kit = typeof(setmetatable({} :: { b: Vox.Body, nx: number, ny: number, nz: number, rounds: { any } }, Kit))
export type Paint = { c: Color3, m: Enum.Material?, t: number?, r: number?, v: string? }
export type Part = { name: string, b: Vox.Body, at: Vector3, pivot: Vector3, parent: string? } -- at: угол сетки, pivot: ось поворота, всё в кубиках от точки под центром машины
export type Spec = { id: string, cell: number, pal: { [number]: Paint }, parts: { Part } }

function Kit.new(nx: number, ny: number, nz: number): Kit
	return setmetatable({ b = Vox.new(nx, ny, nz, false), nx = nx, ny = ny, nz = nz, rounds = {} }, Kit)
end

-- запомнить круглое: целым оно рисуется настоящим кругом (MachineSkin). a: ось 1 x, 2 y, 3 z; c1, c2 центр по двум другим осям
function Kit.round(k: Kit, a: number, c1: number, c2: number, r: number, t0: number, t1: number, wheel: any?)
	for _, q in k.rounds do
		if q.a == a and q.c1 == c1 and q.c2 == c2 and q.r == r and q.t0 <= t0 and q.t1 >= t1 then return end
	end
	table.insert(k.rounds, { a = a, c1 = c1, c2 = c2, r = r, t0 = t0, t1 = t1, wheel = wheel })
end
-- колесо и его отражение: x0 наружная сторона, x1 внутренняя (левый борт)
function Kit.disk(k: Kit, x0: number, x1: number, cy: number, cz: number, r: number, rim: number, hub: number)
	local I = Kit.I
	k:round(1, cy, cz, r, x0, x1, { { x0 + 0.5, x1 + 1, r, I.RB }, { x0 + 0.35, x0 + 1, r * rim, I.W }, { x0 + 0.1, x0 + 1, r * hub, I.ST } })
	local X0, X1 = k.nx - 1 - x1, k.nx - 1 - x0
	k:round(1, cy, cz, r, X0, X1, { { X0, X1 + 0.5, r, I.RB }, { X1, X1 + 0.65, r * rim, I.W }, { X1, X1 + 0.9, r * hub, I.ST } })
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
	if m ~= 0 then k:round(1, cy, cz, r, x0, x1) end
	k:each(x0, x1, math.floor(cy - r), math.ceil(cy + r), math.floor(cz - r), math.ceil(cz + r), function(_, y, z)
		return (y + 0.5 - cy) ^ 2 + (z + 0.5 - cz) ^ 2 <= r * r and m or nil
	end)
end
function Kit.cylY(k: Kit, cx: number, cz: number, r: number, y0: number, y1: number, m: number)
	if m ~= 0 then k:round(2, cx, cz, r, y0, y1) end
	k:each(math.floor(cx - r), math.ceil(cx + r), y0, y1, math.floor(cz - r), math.ceil(cz + r), function(x, _, z)
		return (x + 0.5 - cx) ^ 2 + (z + 0.5 - cz) ^ 2 <= r * r and m or nil
	end)
end
function Kit.cylZ(k: Kit, cx: number, cy: number, r: number, z0: number, z1: number, m: number)
	if m ~= 0 then k:round(3, cx, cy, r, z0, z1) end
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
	(k.b :: any).rounds = k.rounds
	return k.b
end

-- ---------- общие цвета: у всех машин номера одинаковые ----------
Kit.I = {
	G = 1, D = 2, S = 3, T = 4, T2 = 5, W = 6, RB = 7, ST = 8, GL = 9, E = 10, E2 = 11, E3 = 12, GR = 13, LOG = 14,
	LAMP = 15, SL = 16, RED = 17, BLK = 18, LB = 19, YEL = 20, WH = 21, ST2 = 22, OR = 23,
}
local C = Color3.fromRGB
local function mix(a: Color3, k: number): Color3 return k < 0 and a:Lerp(C(18, 20, 16), -k) or a:Lerp(C(255, 250, 235), k) end
-- main основной, dark и light пятна камуфляжа. Остальное считается от них
function Kit.pal(main: Color3, dark: Color3, light: Color3, more: { [number]: Paint }?): { [number]: Paint }
	local p: { [number]: Paint } = {
		[1] = { c = main }, [2] = { c = dark }, [3] = { c = light }, [4] = { c = C(46, 44, 42) }, [5] = { c = C(66, 62, 57) },
		[6] = { c = mix(main, -0.2) }, [7] = { c = C(32, 32, 35) }, [8] = { c = C(104, 106, 110) },
		[9] = { c = C(70, 150, 176), m = Enum.Material.Glass, r = 0.25 },
		[10] = { c = mix(main, 0.1) }, [11] = { c = mix(dark, 0.08) }, [12] = { c = mix(light, 0.08) },
		[13] = { c = C(38, 40, 36) }, [14] = { c = C(128, 90, 56) }, [15] = { c = C(255, 238, 190), m = Enum.Material.Neon },
		[16] = { c = mix(main, -0.12) }, [17] = { c = C(176, 40, 34) }, [18] = { c = C(18, 18, 20) }, [19] = { c = C(140, 104, 66) },
		[20] = { c = C(226, 172, 44) }, [21] = { c = C(226, 226, 220) }, [22] = { c = C(66, 68, 72) }, [23] = { c = C(214, 110, 40) },
		[63] = { c = C(74, 72, 68) },
	}
	for i, v in more or {} do p[i] = v end
	return p
end
Kit.CAMO = { [1] = { 2, 3 }, [10] = { 11, 12 } }

-- ---------- гусеницы ----------
-- x0..x1 левая гусеница (правая зеркально); f и b: переднее и заднее колёса { z, y, r }; z0..z1 где лента лежит на земле
export type Tracks = { x0: number, x1: number, f: { number }, b: { number }, z0: number, z1: number, wheels: { number }, wr: number, wy: number }
function Kit.tracks(k: Kit, o: Tracks)
	local I = Kit.I
	local f, b = o.f, o.b
	local P = {
		{ o.z0, 0 }, { o.z1, 0 }, { b[1] + 0.9 * b[3], b[2] - 0.45 * b[3] }, { b[1], b[2] + b[3] },
		{ f[1], f[2] + f[3] }, { f[1] - 0.9 * f[3], f[2] - 0.45 * f[3] },
	}
	local function inside(z: number, y: number): boolean
		if (z - f[1]) ^ 2 + (y - f[2]) ^ 2 < f[3] ^ 2 or (z - b[1]) ^ 2 + (y - b[2]) ^ 2 < b[3] ^ 2 then return true end
		for i = 1, 6 do
			local p, q = P[i], P[i % 6 + 1]
			if (q[1] - p[1]) * (y - p[2]) - (q[2] - p[2]) * (z - p[1]) < 0 then return false end
		end
		return true
	end
	for _, w in o.wheels do k:disk(o.x0, o.x1 - 1, o.wy, w, o.wr, 0.7, 0.34) end
	k:disk(o.x0 + 1, o.x1 - 1, f[2], f[1], f[3] - 1.4, 0.8, 0.4) k:disk(o.x0 + 1, o.x1 - 1, b[2], b[1], b[3] - 1.4, 0.8, 0.4)
	local top = math.ceil(math.max(f[2] + f[3], b[2] + b[3]))
	k:eachPair(o.x0, o.x1, 0, top, math.floor(f[1] - f[3]) - 1, math.ceil(b[1] + b[3]) + 1, function(x, y, z)
		local cy, cz = y + 0.5, z + 0.5
		if not inside(cz, cy) then return nil end
		for i = 0, 7 do
			local a = i * math.pi / 4
			if not inside(cz + 1.3 * math.cos(a), cy + 1.3 * math.sin(a)) then
				local s = (cz < f[1] or cz > b[1]) and y or z
				return s % 3 == 0 and I.T2 or I.T
			end
		end
		for _, w in o.wheels do
			local r = math.sqrt((cz - w) ^ 2 + (cy - o.wy) ^ 2)
			if r < o.wr then
				if r < 1.3 then return I.ST end
				if x == o.x0 then return nil end
				if r > o.wr - 1 then return I.RB end
				return (x == o.x0 + 1 and r < 2.1) and I.D or I.W
			end
		end
		local a = math.sqrt((cz - f[1]) ^ 2 + (cy - f[2]) ^ 2)
		local c = math.sqrt((cz - b[1]) ^ 2 + (cy - b[2]) ^ 2)
		if x > o.x0 and (a < f[3] - 1.4 or c < b[3] - 1.4) then return (a < 1.2 or c < 1.2) and I.ST or I.W end
		return x == o.x1 and I.GR or nil
	end)
end

-- колесо машины: резина с грунтозацепами, диск, ступица. x0 наружная сторона, x1 внутренняя (левая сторона, правая зеркально)
function Kit.wheel(k: Kit, x0: number, x1: number, cy: number, cz: number, r: number)
	local I = Kit.I
	k:disk(x0, x1, cy, cz, r, 0.58, 0.24)
	k:eachPair(x0, x1, math.floor(cy - r), math.ceil(cy + r), math.floor(cz - r), math.ceil(cz + r), function(x, y, z)
		local dy, dz = y + 0.5 - cy, z + 0.5 - cz
		local d = math.sqrt(dy * dy + dz * dz)
		if d > r then return nil end
		if d > r * 0.58 then
			if d > r - 1 and (x == x0 or x == x1) and (y + z) % 3 == 0 then return I.T2 end
			return I.RB
		end
		if x == x0 then return d < r * 0.22 and I.ST or nil end
		if d < r * 0.3 then return I.ST end
		return x == x0 + 1 and (d > r * 0.46 and I.D or I.W) or I.W
	end)
end

-- оси и рёбра: коробка с прорезями (решётка моторного отсека). Ось z: чередование рядов
function Kit.grille(k: Kit, x0: number, x1: number, y: number, z0: number, z1: number, a: number, b: number)
	for z = z0, z1 do k:box(x0, x1, y, y, z, z, z % 2 == 0 and a or b) end
end

-- пулемёт на станке, смотрит вперёд: x середина, y ось ствола, z казённик
function Kit.mg(k: Kit, x: number, y: number, z: number, len: number)
	local I = Kit.I
	k:box(x, x, y, y, z - len, z, I.ST2) k:box(x, x, y, y, z - len, z - len, I.BLK)
	k:box(x - 1, x + 1, y - 1, y, z + 1, z + 5, I.ST2) k:box(x, x, y + 1, y + 1, z + 1, z + 3, I.ST)
	k:box(x + 2, x + 3, y - 1, y, z + 1, z + 4, I.D) k:box(x, x, y - 3, y - 2, z + 2, z + 3, I.ST)
end

return Kit
