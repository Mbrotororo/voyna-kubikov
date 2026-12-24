--!native
--!optimize 2
-- Сетка улиц мегаполиса (карта city): только числа, одинаково у сервера и игрока. На неё опираются Ground (высота земли) и City (что где стоит).
-- Вдоль каждой оси чередуются полосы улиц и кварталы. Полосы 0..36: каждая четвёртая проспект шириной 128, остальные улицы по 80. Кварталы 0..35 по 368.
local G = {}
local floor, abs, min, max, sqrt = math.floor, math.abs, math.min, math.max, math.sqrt

G.Y = 55.8 -- проезжая часть. Тротуары и дворы на полстада выше
G.EDGE = 8344 -- край города, дальше зелёные холмы
G.BLOCK, G.UNIT = 368, 1840
local EDGE, UNIT, BLOCK = G.EDGE, 1840, 368
local WALK = G.Y + 0.5
G.WALK = WALK
G.BASE = { x0 = 6504, x1 = 8216, z = 1800 } -- здесь улиц нет: места баз (x по модулю)

-- номер полосы или квартала. Чётное: полоса улицы номер n / 2, нечётное: квартал (n - 1) / 2. Второе число: место внутри, от начала
local function part(u: number): (number, number)
	local t = u + EDGE
	local k = t // UNIT
	local r = t - k * UNIT
	if r < 128 then return k * 8, r end
	if r < 496 then return k * 8 + 1, r - 128 end
	if r < 576 then return k * 8 + 2, r - 496 end
	if r < 944 then return k * 8 + 3, r - 576 end
	if r < 1024 then return k * 8 + 4, r - 944 end
	if r < 1392 then return k * 8 + 5, r - 1024 end
	if r < 1472 then return k * 8 + 6, r - 1392 end
	return k * 8 + 7, r - 1472
end
G.part = part
-- где начинается полоса или квартал и какой он ширины
local FROM = { [0] = 0, 128, 496, 576, 944, 1024, 1392, 1472 }
function G.from(n: number): (number, number)
	return -EDGE + n // 8 * UNIT + FROM[n % 8], n % 2 == 1 and BLOCK or n % 8 == 0 and 128 or 80
end
function G.mid(n: number): number local a, w = G.from(n) return a + w / 2 end

-- ---------- река ----------
-- клетка сетки (части по x и по z) -> { вид, поворот }. 1: течёт вдоль z, 2: вдоль x, 3: поворот (плитка rekau с этим поворотом)
G.River = {} :: { [number]: { number } }
local River = G.River
local function key(px: number, pz: number): number return px * 128 + pz end
G.key = key
do
	-- вниз по столбцу 21, потом 23, потом 20. Повороты: откуда и куда смотрит плитка, см. City
	local function down(c: number, a: number, b: number) for p = a, b do River[key(c * 2 + 1, p)] = { 1, 0 } end end
	local function across(r: number, a: number, b: number) for p = a, b do River[key(p, r * 2 + 1)] = { 2, 1 } end end
	down(21, 0, 20) across(10, 44, 46) down(23, 22, 42) across(21, 42, 46) down(20, 44, 72)
	River[key(43, 21)] = { 3, 3 } River[key(47, 21)] = { 3, 1 } River[key(47, 43)] = { 3, 2 } River[key(41, 43)] = { 3, 0 }
end
-- сколько стадов от берега (от края квартала с рекой) внутрь русла. nil: реки тут нет
local function deep(x: number, z: number): number?
	local ax, az = abs(x), abs(z)
	if ax > EDGE + 2000 or az > EDGE + 2000 then return nil end
	local px, ox = part(x)
	if az >= EDGE then -- за городом река уходит прямо
		local c = z < 0 and 43 or 41
		return px == c and min(ox, BLOCK - ox) or nil
	end
	if ax >= EDGE then return nil end
	local pz, oz = part(z)
	local r = River[px * 128 + pz]
	if not r then return nil end
	if r[1] == 1 then return min(ox, BLOCK - ox) end
	if r[1] == 2 then return min(oz, BLOCK - oz) end
	local q = r[2]
	local cx, cz = (q == 0 or q == 3) and BLOCK - ox or ox, (q == 0 or q == 1) and BLOCK - oz or oz
	local d = sqrt(cx * cx + cz * cz)
	return max(0, min(d, BLOCK - d))
end
G.deep = deep

function G.inBase(x: number, z: number): boolean
	local a = abs(x)
	return a > G.BASE.x0 and a < G.BASE.x1 and abs(z) < G.BASE.z
end

-- высота земли города без воронок. nil: точка за городом
function G.height(x: number, z: number): number?
	if x <= -EDGE or x >= EDGE or z <= -EDGE or z >= EDGE then return nil end
	local d = deep(x, z)
	if d then
		if d <= 24 then return WALK end
		return d >= 52 and WALK - 21.5 or WALK - (d - 24) / 28 * 21.5
	end
	local px, ox = part(x)
	local pz, oz = part(z)
	local road = false
	if px % 2 == 0 then
		if px % 8 == 0 then local e = abs(ox - 64) road = e < 52 and (e > 10 or pz % 2 == 0) else road = abs(ox - 40) < 28 end
	end
	if not road and pz % 2 == 0 then
		if pz % 8 == 0 then local e = abs(oz - 64) road = e < 52 and (e > 10 or px % 2 == 0) else road = abs(oz - 40) < 28 end
	end
	if road and G.inBase(x, z) then road = false end
	return road and G.Y or WALK
end
return G
