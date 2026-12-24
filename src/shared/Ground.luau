--!native
--!optimize 2
-- Земля карты: высота, наклон, чем покрыта. Только формулы, одинаково у сервера и игрока.
-- На height и normal опираются танки, самолёты и пули, поэтому имена функций не менять.
-- Карту выбирает Map.load, он же добавляет сюда ровные площадки, дороги и воронки.
local CG = require(script.Parent.CityGrid)
local Ground = {}

Ground.HALF = 8928 -- край карты от центра (5 км на 5 км)
Ground.LEVEL = 40 -- уровень воды, льда и дна сухого русла
Ground.kind = "winter"
local LEVEL = Ground.LEVEL
local kind, seed = "winter", 1.37

local M, C = Enum.Material, Color3.fromRGB
-- чем покрыта земля: материал и цвет
Ground.Paint = {
	winter = {
		main = { M.Snow, C(236, 242, 250) }, second = { M.Snow, C(236, 242, 250) }, rock = { M.Rock, C(118, 124, 134) }, yard = { M.Snow, C(236, 242, 250) },
		road = { M.Asphalt, C(104, 108, 116) }, bed = { M.Ice, C(168, 206, 230) }, burn = { M.Mud, C(74, 64, 58) }, ash = { M.Basalt, C(46, 42, 40) }, bare = { M.Ground, C(132, 120, 108) }, gravel = { M.Slate, C(116, 122, 130) },
	},
	desert = {
		main = { M.Sand, C(212, 180, 130) }, second = { M.Sand, C(212, 180, 130) }, rock = { M.Sandstone, C(186, 124, 84) }, yard = { M.Ground, C(182, 146, 102) },
		road = { M.Asphalt, C(122, 108, 92) }, bed = { M.Limestone, C(150, 128, 108) }, burn = { M.Mud, C(96, 74, 54) }, ash = { M.Basalt, C(50, 43, 38) }, bare = { M.Ground, C(182, 146, 102) }, gravel = { M.Limestone, C(150, 128, 108) },
	},
	forest = {
		main = { M.Grass, C(100, 118, 64) }, second = { M.LeafyGrass, C(84, 102, 54) }, rock = { M.Rock, C(112, 112, 106) }, yard = { M.Ground, C(122, 102, 74) },
		road = { M.Asphalt, C(86, 86, 88) }, bed = { M.Mud, C(70, 56, 44) }, burn = { M.Mud, C(70, 56, 44) }, ash = { M.Basalt, C(42, 38, 35) }, bare = { M.Ground, C(122, 102, 74) }, gravel = { M.Slate, C(116, 112, 102) },
	},
	city = {
		main = { M.Grass, C(96, 118, 62) }, second = { M.Grass, C(96, 118, 62) }, rock = { M.Rock, C(118, 116, 110) }, yard = { M.Pavement, C(150, 148, 142) },
		road = { M.Asphalt, C(74, 75, 78) }, bed = { M.Mud, C(84, 80, 68) }, burn = { M.Mud, C(78, 66, 54) }, ash = { M.Basalt, C(44, 41, 39) }, bare = { M.Ground, C(128, 110, 86) }, gravel = { M.Slate, C(118, 116, 110) },
	},
}
Ground.City = nil :: any -- на карте city: { cover = чем покрыта точка, free = свободна ли } от City.luau

-- те же покрытия для дальних плит. Одинаковый цвет на детали и на рельефе выглядит по-разному,
-- поэтому цвета подобраны по снимкам: шва между ближней и дальней землёй не видно
Ground.Far = {
	winter = {
		main = { M.Snow, C(248, 255, 255) }, second = { M.Snow, C(240, 249, 252) }, rock = { M.Slate, C(112, 131, 137) }, yard = { M.Snow, C(248, 255, 255) },
		bed = { M.Ice, C(149, 185, 209) }, burn = { M.SmoothPlastic, C(102, 95, 84) }, ash = { M.SmoothPlastic, C(50, 46, 44) }, bare = { M.SmoothPlastic, C(150, 144, 136) }, gravel = { M.Slate, C(118, 132, 138) },
	},
	desert = {
		main = { M.Sand, C(246, 222, 154) }, second = { M.Sand, C(240, 214, 148) }, rock = { M.Sandstone, C(253, 175, 105) }, yard = { M.SmoothPlastic, C(158, 134, 98) },
		bed = { M.Limestone, C(176, 148, 104) }, burn = { M.SmoothPlastic, C(120, 104, 80) }, ash = { M.SmoothPlastic, C(56, 48, 42) }, bare = { M.SmoothPlastic, C(176, 146, 106) }, gravel = { M.Slate, C(168, 132, 96) },
	},
	forest = {
		main = { M.Grass, C(140, 145, 78) }, second = { M.Grass, C(108, 118, 52) }, rock = { M.Slate, C(112, 110, 103) }, yard = { M.SmoothPlastic, C(104, 93, 70) },
		bed = { M.SmoothPlastic, C(100, 92, 71) }, burn = { M.SmoothPlastic, C(100, 92, 71) }, ash = { M.SmoothPlastic, C(48, 43, 38) }, bare = { M.SmoothPlastic, C(108, 95, 72) }, gravel = { M.Slate, C(112, 108, 98) },
	},
	city = {
		main = { M.Grass, C(132, 144, 78) }, second = { M.Grass, C(112, 126, 62) }, rock = { M.Slate, C(118, 116, 110) }, yard = { M.SmoothPlastic, C(120, 118, 112) },
		bed = { M.SmoothPlastic, C(92, 88, 74) }, burn = { M.SmoothPlastic, C(96, 86, 72) }, ash = { M.SmoothPlastic, C(48, 44, 41) }, bare = { M.SmoothPlastic, C(126, 110, 88) }, gravel = { M.Slate, C(118, 116, 110) },
	},
}

local noise, abs, max, min, floor, sqrt = math.noise, math.abs, math.max, math.min, math.floor, math.sqrt
local function smooth(a: number, b: number, x: number): number
	local t = max(0, min(1, (x - a) / (b - a)))
	return t * t * (3 - 2 * t)
end

-- ---------- ячейки: быстрый поиск площадок, дорог и воронок рядом с точкой ----------
local CELL = 256
type Bin = { [number]: { any } }
local pads: Bin, roads: Bin, holes: Bin, caves: Bin, ditches: Bin = {}, {}, {}, {}, {}
Ground.Roads = {} :: { any }
Ground.Holes = {} :: { any }
Ground.Ash = {} :: { { number } } -- выжженные ядерной бомбой круги: x, z, радиус воронки
local function cell(x: number, z: number): number return (floor(x / CELL) + 512) * 1024 + floor(z / CELL) + 512 end
local function put(bin: Bin, x0: number, z0: number, x1: number, z1: number, v: any)
	for ix = floor(x0 / CELL), floor(x1 / CELL) do
		for iz = floor(z0 / CELL), floor(z1 / CELL) do
			local k = (ix + 512) * 1024 + iz + 512
			local l = bin[k]
			if not l then l = {} bin[k] = l end
			table.insert(l, v)
		end
	end
end

function Ground.set(k: string, s: number)
	kind = Ground.Paint[k] and k or "winter"
	seed = 1.37 + s * 7.13
	Ground.kind = kind
	pads, roads, holes, caves, ditches = {}, {}, {}, {}, {}
	Ground.Roads, Ground.Holes, Ground.Caves, Ground.Quiet, Ground.Ash = {}, {}, {}, {}, {}
end

-- ---------- река (зимой лёд, в пустыне сухое русло) ----------
function Ground.river(z: number): number
	if kind == "city" then return 1e9 end -- у города река по сетке улиц: CityGrid.deep
	return 1500 + 620 * noise(z / 2600, seed, 4.4) + 90 * noise(z / 700, seed, 8.8)
end

-- ---------- голый рельеф ----------
-- горы: острые хребты с отрогами. k: насколько они здесь высокие, 0..1
local function peaks(x: number, z: number): number
	local a = 1 - abs(noise(x / 1700, z / 1700, seed + 31)) * 2
	local b = 1 - abs(noise(x / 640, z / 640, seed + 37)) * 2
	local c = 1 - abs(noise(x / 230, z / 230, seed + 43)) * 2
	a = max(a, 0)
	return a * a * (0.62 + 0.28 * max(b, 0) + 0.1 * c)
end
-- овраг: извилистая щель, 0 нет, 1 дно
local function gully(x: number, z: number, size: number, wide: number): number
	local v = abs(noise(x / size, z / size, seed + 61))
	if v > wide then return 0 end
	local q = 1 - smooth(wide * 0.18, wide, v)
	return q * smooth(-0.12, 0.12, noise(x / 2300, z / 2300, seed + 67))
end
local function raw(x: number, z: number): number
	if kind == "city" then
		local y = CG.height(x, z)
		if y then return y end
		local d = CG.deep(x, z)
		if d and d > 24 then return d >= 52 and CG.WALK - 21.5 or CG.WALK - (d - 24) / 28 * 21.5 end
		-- за городом поднимаются зелёные холмы
		local e = max(abs(x), abs(z)) - CG.EDGE
		local k = smooth(30, 1300, e) * (d and 0 or 1)
		if k > 0 and abs(z) > CG.EDGE then local r = CG.mid(z < 0 and 43 or 41) k *= smooth(190, 700, abs(x - r)) end
		return CG.WALK + k * (150 + 210 * noise(x / 1300, z / 1300, seed) + 70 * noise(x / 420, z / 420, seed + 11) + 12 * noise(x / 120, z / 120, seed + 21))
	end
	local h
	-- координаты слегка смяты, чтобы склоны не были одинаковыми
	local wx, wz = x + 190 * noise(x / 940, z / 940, seed + 5), z + 190 * noise(x / 940, z / 940, seed + 9)
	local n1 = noise(x / 2100, z / 2100, seed)
	local n2 = noise(wx / 680, wz / 680, seed + 11)
	local n3 = noise(wx / 240, wz / 240, seed + 21)
	local edge = smooth(4200, 8700, abs(z)) -- к северу и югу всё выше
	local high = smooth(0, 0.42, noise(x / 2700, z / 2700, seed + 71)) -- отдельные горы посреди карты
	local mild = smooth(500, 1500, sqrt(x * x + z * z)) -- у середины спокойнее
	if kind == "desert" then
		local d = 1 - abs(noise(x / 420 + n1, z / 900, seed + 21)) * 2.2 -- барханы, вытянутые поперёк ветра
		local sea = smooth(-0.2, 0.15, noise(x / 2600, z / 2600, seed + 81))
		h = 92 + 64 * n1 + 46 * n2 + 13 * n3 + 30 * max(d, 0) ^ 2 * sea
		-- столовые скалы уступами
		local m = noise(wx / 1250, wz / 1250, seed + 31) + 0.05 * n3
		h += (smooth(0.25, 0.31, m) * 78 + smooth(0.36, 0.41, m) * 66 + smooth(0.47, 0.51, m) * 54) * mild
		h += (edge * 230 + high * 190 * mild) * peaks(wx, wz)
		h -= 46 * gully(wx, wz, 980, 0.055) * mild -- каньоны
	elseif kind == "forest" then
		h = 108 + 96 * n1 + 92 * n2 + 34 * n3 + 3.5 * noise(x / 66, z / 66, seed + 27)
		h += (edge * 380 + high * 330 * mild) * peaks(wx, wz)
		h -= 34 * gully(wx, wz, 760, 0.075) * mild
		h -= 20 * gully(wx + 3000, wz, 330, 0.09) * mild -- мелкие овражки
	else
		h = 106 + 100 * n1 + 104 * n2 + 32 * n3 + 3 * noise(x / 74, z / 74, seed + 27)
		h += (edge * 470 + high * 400 * mild) * peaks(wx, wz)
		h -= 36 * gully(wx, wz, 840, 0.07) * mild
	end
	local d = abs(x - Ground.river(z))
	if d < 560 then h = LEVEL - 5 + (h - LEVEL + 5) * smooth(64, 560, d) end
	if kind == "winter" then return max(h, LEVEL) end -- озёра и река замёрзли
	return max(h, LEVEL - 5)
end
Ground.raw = raw

function Ground.pad(x: number, z: number, hx: number, hz: number, blend: number, y: number?): number
	local py = y or max(floor(Ground.height(x, z)), LEVEL + 8)
	local p = { x = x, z = z, hx = hx, hz = hz, blend = blend, y = py }
	put(pads, x - hx - blend, z - hz - blend, x + hx + blend, z + hz + blend, p)
	return py
end

-- ya, yb: высота полотна в концах; не задана: дорога повторяет землю
function Ground.addRoad(ax: number, az: number, bx: number, bz: number, half: number, look: string?, ya: number?, yb: number?)
	local dx, dz = bx - ax, bz - az
	local s = { ax = ax, az = az, dx = dx, dz = dz, l2 = max(dx * dx + dz * dz, 1), half = half, look = look, ya = ya, yb = yb }
	table.insert(Ground.Roads, s)
	local e = half + 80
	put(roads, min(ax, bx) - e, min(az, bz) - e, max(ax, bx) + e, max(az, bz) + e, s)
end

-- расстояние до края ближайшей дороги (меньше нуля: точка на дороге) и ближайшая точка на её оси
local function roadGap(x: number, z: number): (number, number, number, number?)
	local best, cx, cz, cy = 1e9, x, z, nil :: number?
	local l = roads[cell(x, z)]
	if l then
		for _, s in l do
			local px, pz = x - s.ax, z - s.az
			local t = max(0, min(1, (px * s.dx + pz * s.dz) / s.l2))
			px -= s.dx * t pz -= s.dz * t
			local g = sqrt(px * px + pz * pz) - s.half
			if g < best then best, cx, cz, cy = g, x - px, z - pz, s.ya and s.ya + (s.yb - s.ya) * t end
		end
	end
	return best, cx, cz, cy
end
Ground.roadGap = roadGap

-- окоп: дно шириной half * 2, глубина d
function Ground.trench(ax: number, az: number, bx: number, bz: number, half: number, d: number)
	local dx, dz = bx - ax, bz - az
	local e = half + 12
	put(ditches, min(ax, bx) - e, min(az, bz) - e, max(ax, bx) + e, max(az, bz) + e, { ax, az, dx, dz, max(dx * dx + dz * dz, 1), half, d })
end
local function ditch(x: number, z: number): number
	local l = ditches[cell(x, z)]
	if not l then return 0 end
	local s = 0
	for _, c in l do
		local px, pz = x - c[1], z - c[2]
		local t = max(0, min(1, (px * c[3] + pz * c[4]) / c[5]))
		px -= c[3] * t pz -= c[4] * t
		local g = sqrt(px * px + pz * pz) - c[6]
		if g < 9 then s = min(s, g < 4.5 and -c[7] * (1 - smooth(0, 4.5, g)) or 0) if g > 3 and s == 0 then s = 1.8 * smooth(3, 5.5, g) * (1 - smooth(6, 9, g)) end end
	end
	return s
end

-- высота без воронок
local function whole(x: number, z: number): number
	local h = raw(x, z)
	-- дорога поперёк ровная, подъёмы пологие: где надо, срезает склон или идёт по насыпи. На реке насыпи нет
	local g, cx, cz, cy = roadGap(x, z)
	if g < 74 and abs(x - Ground.river(z)) > 130 then
		local y = max(cy or raw(cx, cz), LEVEL + 3)
		local w = min(74, 16 + abs(h - y) * 1.5)
		if g < w then h += (y - h) * (1 - smooth(3, w, g)) end
	end
	local l = pads[cell(x, z)]
	if l then
		for _, p in l do
			local ex, ez = max(abs(x - p.x) - p.hx, 0), max(abs(z - p.z) - p.hz, 0)
			local d = sqrt(ex * ex + ez * ez)
			if d < p.blend then h += (p.y - h) * (1 - smooth(0, p.blend, d)) end
		end
	end
	return h + ditch(x, z)
end

local function dug(x: number, z: number): number
	local l = holes[cell(x, z)]
	if not l then return 0 end
	local s, low = 0, 16 -- low: глубже самой большой воронки не бывает
	for _, c in l do
		if c[4] > low then low = c[4] end
		local dx, dz = x - c[1], z - c[2]
		local q = sqrt(dx * dx + dz * dz) / c[3]
		if q < 1 then s -= c[4] * (1 - q * q)
		elseif q < 1.5 then s += c[4] * 0.8 * (q - 1) * (1.5 - q) * 4 end -- валик вокруг
	end
	return max(-low, min(low > 16 and 9 or 4, s))
end

function Ground.pit(x: number, z: number): number return dug(x, z) end -- глубина воронки в точке, со знаком минус

-- ---------- пещеры и туннели ----------
-- Каждый кусок: ход из точки a в точку b (координаты пола), r полширины, h высота. Зал: a = b.
-- rough: насколько неровные стены. Земля над ними остаётся целой.
export type Hole = { ax: number, ay: number, az: number, dx: number, dy: number, dz: number, l2: number, r: number, h: number, rough: number }
Ground.Caves = {} :: { Hole }
Ground.Quiet = {} :: { { number } } -- у входов ничего не растёт
function Ground.tunnel(a: Vector3, b: Vector3, r: number, h: number, rough: number)
	local d = b - a
	local c: Hole = { ax = a.X, ay = a.Y, az = a.Z, dx = d.X, dy = d.Y, dz = d.Z, l2 = max(d.X * d.X + d.Z * d.Z, 1e-6), r = r, h = h, rough = rough }
	table.insert(Ground.Caves, c)
	local e = r + 12
	put(caves, min(a.X, b.X) - e, min(a.Z, b.Z) - e, max(a.X, b.X) + e, max(a.Z, b.Z) + e, c)
end
function Ground.cavesAt(x: number, z: number): { Hole }? return caves[cell(x, z)] :: any end

-- расстояние от точки до стены пещеры: меньше нуля внутри (воздух). Далеко от пещер: 1e9
function Ground.cave(x: number, y: number, z: number): number
	local l = caves[cell(x, z)]
	if not l then return 1e9 end
	local best = 1e9
	for _, c in l :: any do
		local px, pz = x - c.ax, z - c.az
		local t = max(0, min(1, (px * c.dx + pz * c.dz) / c.l2))
		px -= c.dx * t pz -= c.dz * t
		local floorY = c.ay + c.dy * t
		local flat = sqrt(px * px + pz * pz)
		if flat > c.r + 10 or y > floorY + c.h + 10 or y < floorY - 10 then continue end
		-- свод: полуэллипс над полом, у пола стены почти прямые
		local up = max(y - floorY - c.h * 0.42, 0) / (c.h * 0.58)
		local d = (sqrt((flat / c.r) ^ 2 + up * up) - 1) * min(c.r, c.h * 0.58)
		if c.rough > 0 then d += c.rough * (noise(x / 11, y / 9, z / 11) + 0.5 * noise(x / 4.7, y / 4.7, z / 4.7)) end
		d = max(d, floorY - y)
		if d < best then best = d end
	end
	return best
end

-- на что встанет предмет, который сейчас на высоте y: пол пещеры, если он в ней, иначе земля
function Ground.under(x: number, y: number, z: number): number
	local top = Ground.height(x, z)
	if y > top - 2 or not caves[cell(x, z)] then
		if y > top - 2 and y < top + 3 and caves[cell(x, z)] and Ground.cave(x, top - 3, z) < 0 then y = top - 3 else return top end -- край ямы
	end
	if Ground.cave(x, y + 1.5, z) >= 0 and Ground.cave(x, y + 4, z) >= 0 then return top end
	local best = -1e9
	for _, c in caves[cell(x, z)] :: any do
		local px, pz = x - c.ax, z - c.az
		local t = max(0, min(1, (px * c.dx + pz * c.dz) / c.l2))
		px -= c.dx * t pz -= c.dz * t
		local f = c.ay + c.dy * t
		if sqrt(px * px + pz * pz) < c.r and f <= y + 4 and y < f + c.h + 2 and (best < -1e8 or f < best) then best = f end
	end
	return best > -1e8 and best or top
end
function Ground.inside(p: Vector3): boolean -- точка под землёй, в пещере
	return caves[cell(p.X, p.Z)] ~= nil and p.Y < Ground.height(p.X, p.Z) - 1 and Ground.cave(p.X, p.Y, p.Z) < 0
end

function Ground.height(x: number, z: number): number
	return whole(x, z) + dug(x, z)
end

function Ground.normal(x: number, z: number): Vector3
	local e = 2
	local dx = Ground.height(x + e, z) - Ground.height(x - e, z)
	local dz = Ground.height(x, z + e) - Ground.height(x, z - e)
	return Vector3.new(-dx, 2 * e, -dz).Unit
end

-- воронка от взрыва: глубина d в середине, радиус r
Ground.MAXHOLES = 900
function Ground.dig(x: number, z: number, r: number, d: number): boolean
	if #Ground.Holes >= Ground.MAXHOLES then return false end
	local c = { x, z, r, d }
	table.insert(Ground.Holes, c)
	if r > 100 then -- ядерная воронка: вокруг гарь. d меньше нуля: воронку засыпали, гари тоже нет
		if d > 0 then table.insert(Ground.Ash, { x, z, r })
		else for i, a in Ground.Ash do if a[1] == x and a[2] == z then table.remove(Ground.Ash, i) break end end end
	end
	put(holes, x - r * 1.5, z - r * 1.5, x + r * 1.5, z + r * 1.5, c)
	return true
end

-- новый бой: ни одной воронки
function Ground.heal()
	table.clear(Ground.Holes) table.clear(Ground.Ash) table.clear(holes)
end

-- чем покрыта точка: ключ из Ground.Paint. slope: на сколько стадов земля поднимается за стад
Ground.ASH = 4.4 -- до скольких радиусов воронки тянется гарь
function Ground.cover(x: number, z: number, h: number, slope: number): string
	for _, a in Ground.Ash do
		local q = sqrt((x - a[1]) ^ 2 + (z - a[2]) ^ 2) / a[3]
		if q < Ground.ASH then
			local n = noise(x / 90, z / 90, seed + 81) + 0.5 * noise(x / 24, z / 24, seed + 83)
			if q < 2.7 + n * 1.2 then return q < 1.5 and n > 0.28 and "burn" or "ash" end -- сплошная гарь с рваным краем
			if q < 3.5 + n * 1.2 then return "burn" end -- дальше голая земля языками
		end
	end
	local l = holes[cell(x, z)]
	if l and dug(x, z) < -0.8 then return "burn" end
	if kind == "city" and Ground.City then
		local c = Ground.City.cover(x, z)
		if c then return c end
	end
	if roadGap(x, z) < 0 and (h > LEVEL + 1 or abs(x - Ground.river(z)) > 130) then return "road" end
	if slope > (kind == "desert" and 0.62 or 0.86) + 0.2 * noise(x / 31, z / 31, seed + 13) then return "rock" end
	if kind == "forest" and h > 330 + 60 * noise(x / 120, z / 120, seed + 17) then return "rock" end -- вершины голые
	if kind == "desert" then
		if abs(x - Ground.river(z)) < 80 and h < LEVEL + 6 then return "bed" end
	elseif h < LEVEL + (kind == "winter" and 0.05 or 1) then return "bed" end
	local p = pads[cell(x, z)]
	if p then
		for _, q in p do
			if abs(x - q.x) < q.hx and abs(z - q.z) < q.hz then
				return noise(x / 60, z / 60, seed + 3) > -0.12 and "yard" or "main"
			end
		end
	end
	-- проплешины земли, осыпи на склонах, натоптанные обочины
	local fine = noise(x / 15, z / 15, seed + 71)
	if slope + 0.22 * fine > (kind == "desert" and 0.5 or 0.62) then return "gravel" end
	local worn = noise(x / 58, z / 58, seed + 67) + 0.45 * fine
	if worn > (kind == "winter" and 0.62 or 0.4) or roadGap(x, z) < 5 + 9 * (worn + 0.4) then return "bare" end
	return noise(x / 240, z / 240, seed + 51) + 0.3 * fine > 0.08 and "second" or "main"
end

-- свободна ли точка от построек, дорог и воды (для деревьев и камней)
function Ground.free(x: number, z: number, gap: number): boolean
	if kind == "city" and Ground.City and not Ground.City.free(x, z, gap) then return false end
	if abs(x - Ground.river(z)) < 90 or roadGap(x, z) < gap then return false end
	for _, q in Ground.Quiet do if (x - q[1]) ^ 2 + (z - q[2]) ^ 2 < (q[3] + gap) ^ 2 then return false end end
	local l = pads[cell(x, z)]
	if l then
		for _, p in l do
			if abs(x - p.x) < p.hx + gap and abs(z - p.z) < p.hz + gap then return false end
		end
	end
	return true
end

return Ground
