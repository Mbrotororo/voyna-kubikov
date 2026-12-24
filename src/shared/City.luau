--!native
--!optimize 2
-- План современного мегаполиса (карта city): какой квартал где стоит, какие в нём дома, машины и фонари. Улицы и высоты считает CityGrid.
-- City.plan зовёт Map.load: у сервера и у игрока выходит одно и то же.
local CG = require(script.Parent.CityGrid)
local City = {}

local V = Vector3.new
local floor, abs, max, min = math.floor, math.abs, math.max, math.min
local N, B = 36, CG.BLOCK -- кварталов в ряд, сторона квартала
type Rect = { number }
export type Block = { kind: string, tile: string, var: number, rot: number, x: number, z: number, rects: { Rect } }
City.Blocks = {} :: { [number]: Block } -- bx * 64 + bz
City.Tiles = {} :: { { kind: string, var: number, rot: number, x: number, z: number } } -- плитки улиц и дворов: угол и поворот как у построек
City.Point = { A = { 10, 12 }, B = { 25, 23 }, C = { 15, 26 } } -- кварталы точек захвата, флаг стоит на площади в нуле
City.seed = 1

local function hash(a: number, b: number, c: number): number
	local h = (a * 374761393 + b * 668265263 + c * 1274126177 + City.seed * 69069) % 4294967296
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = (h % 65536 * 60493 + bit32.rshift(h, 16) * 19990303 % 65536 * 65536) % 4294967296
	return bit32.bxor(h, bit32.rshift(h, 16)) / 4294967296
end

-- ---------- какой квартал где ----------
-- вид квартала -> плитка земли, сколько у неё вариантов
local TILE: { [string]: { any } } = {
	old = { "dvor", 4 }, mansion = { "park", 3 }, five = { "dvor", 4 }, nine = { "dvor", 4 }, panel = { "dvor", 4 }, new = { "dvor", 4 }, tower = { "delo", 3 }, office = { "delo", 3 }, sky = { "delo", 3 }, sky2 = { "delo", 3 },
	mall = { "stoyan", 1 }, garage = { "stoyan", 1 }, school = { "dvor", 4 }, clinic = { "park", 3 }, museum = { "park", 3 }, cinema = { "plosh", 2 }, square = { "plosh", 2 }, station = { "plosh", 2 },
	park = { "park", 3 }, stadium = { "sport", 1 }, plant = { "prom", 3 }, power = { "prom", 3 }, depot = { "prom", 3 }, site = { "pust", 2 }, waste = { "pust", 2 }, fuel = { "stoyan", 1 },
}
local function weigh(r: Random, list: { any }): string
	local sum = 0
	for i = 2, #list, 2 do sum += list[i] end
	local t = r:NextNumber() * sum
	for i = 1, #list, 2 do t -= list[i + 1] if t <= 0 then return list[i] end end
	return list[1]
end
local DOWN = { "sky", 9, "sky2", 7, "office", 8, "tower", 3, "garage", 1.5, "park", 1.5, "cinema", 1 }
local OLD = { "old", 13, "mansion", 3, "office", 3, "museum", 1, "cinema", 1.2, "park", 2.4, "mall", 1, "square", 1, "school", 1 }
local LIVE = { "five", 7, "nine", 7, "panel", 4, "new", 5, "tower", 2.6, "school", 2, "clinic", 1, "park", 2.6, "mall", 1.2, "fuel", 1, "site", 1.6, "garage", 0.8 }
local WORK = { "plant", 6, "power", 3, "depot", 5, "site", 2, "waste", 2, "fuel", 1, "nine", 1 }
local LOW = { "park", 3, "waste", 2, "depot", 3, "fuel", 1.4, "mansion", 1.6 }
local function choose(r: Random, bx: number, bz: number): string
	for k, p in City.Point do if p[1] == bx and p[2] == bz then return k == "A" and "stadium" or k == "B" and "station" or "park" end end
	if (bx == 17 or bx == 18) and (bz == 17 or bz == 18) then return "square" end
	if (bx < 4 or bx > 31) and abs(bz - 17.5) < 11 then return weigh(r, LOW) end -- над полосами самолёты набирают высоту
	local d = math.sqrt((bx - 17.5) ^ 2 + (bz - 17.5) ^ 2) + r:NextNumber(-0.7, 0.7)
	if d < 4.6 then return weigh(r, DOWN) end
	if d < 8.6 then return weigh(r, OLD) end
	local w = (bx - 17.5) * 0.7 + (bz - 17.5) * 0.7 -- заводы на двух противоположных углах
	if abs(w) > 15.5 then return weigh(r, WORK) end
	return weigh(r, LIVE)
end

-- ---------- что стоит в квартале ----------
-- места в стадах от угла квартала. Поворот: 0 лицом к +z, 1 к -x, 2 к -z, 3 к +x
type Put = (kind: string, x: number, z: number, rot: number, var: number?) -> ()
local LAY: { [string]: (put: Put, r: Random) -> () } = {}
local M = B / 2
local CORNER = { { 1, 1, 0 }, { -1, 1, 1 }, { -1, -1, 2 }, { 1, -1, 3 } } -- угол и поворот углового дома
local SIDE = { { 0, 1, 0 }, { -1, 0, 1 }, { 0, -1, 2 }, { 1, 0, 3 } }
local function corner(put: Put, kind: string, i: number, half: number) local c = CORNER[i] put(kind, M + c[1] * (M - half), M + c[2] * (M - half), c[3]) end
-- вдоль стороны i квартала: shift от её середины, deep половина глубины дома плюс отступ
local function side(put: Put, kind: string, i: number, deep: number, shift: number)
	local s = SIDE[i]
	put(kind, M + s[1] * (M - deep) + (s[1] == 0 and shift or 0), M + s[2] * (M - deep) + (s[2] == 0 and shift or 0), s[3])
end
local function yard(put: Put, r: Random) -- середина двора
	local t = r:NextInteger(1, 4)
	if t < 3 then put("pgo", M + r:NextInteger(-20, 20), M + r:NextInteger(-20, 20), r:NextInteger(0, 3)) end
	for _ = 1, r:NextInteger(1, 4) do put("avto", M + r:NextInteger(-58, 58), M + r:NextInteger(-58, 58), r:NextInteger(0, 3)) end
	if t == 3 then put("kiosk", M + 30, M - 30, r:NextInteger(0, 3)) end
end

function LAY.old(put, r)
	for i = 1, 4 do corner(put, "ugst", i, 60) end
	local gap = r:NextInteger(1, 4)
	for i = 1, 4 do if i ~= gap then side(put, "stal", i, 33, 0) end end
	yard(put, r)
end
function LAY.mansion(put, r)
	for i = 1, 4 do for _, s in { -110, 0, 110 } do if r:NextNumber() < 0.62 and (i % 2 == 1 or s == 0) then side(put, "osob", i, 32, s) end end end
	put(r:NextNumber() < 0.5 and "pam" or "fontan", M, M, 0)
end
function LAY.five(put, r)
	if r:NextNumber() < 0.5 then
		for i = 1, 3, 2 do for _, s in { -91, 91 } do side(put, "khr5", i, 31, s) end end
		put("khr5", M - 60, M, 0) put("super", 310, M, 3)
	else
		for _, s in { -91, 91 } do side(put, "khr5", 2, 31, s) side(put, "khr5", 4, 31, s) end
		put("khr5", M - 30, M - 50, 1) put("khr5", M + 40, M + 60, 3)
	end
	yard(put, r)
end
function LAY.nine(put, r)
	local a = r:NextInteger(0, 1)
	for _, i in { 1 + a, 3 + a } do for _, s in { -84, 84 } do side(put, "khr9", i, 34, s) end end
	if r:NextNumber() < 0.5 then side(put, "super", 2 - a, 44, 0) else put("khr5", M, M, a) end
	yard(put, r)
end
function LAY.panel(put, r)
	for i = 1, 4 do local c = CORNER[i] put("pan16", M + c[1] * (M - 46), M + c[2] * (M - 42), c[2] > 0 and 0 or 2) end
	side(put, "khr9", 1, 34, 0) side(put, "khr9", 3, 34, 0)
	if r:NextNumber() < 0.6 then side(put, "super", 2, 44, 0) end
	yard(put, r)
end
function LAY.new(put, r)
	if r:NextNumber() < 0.5 then
		for i = 1, 4 do corner(put, "ugnov", i, 66) end
		side(put, "nov12", 1, 34, 0) side(put, "nov12", 3, 34, 0)
	else
		corner(put, "ugnov", 1, 66) corner(put, "ugnov", 3, 66)
		for i = 1, 4 do side(put, "nov12", i, 34, i < 3 and -62 or 62) end
	end
	yard(put, r)
end
function LAY.tower(put, r)
	for i = 1, 4 do local c = CORNER[i] if i ~= 4 or r:NextNumber() < 0.6 then put("nov25", M + c[1] * (M - 48), M + c[2] * (M - 48), c[2] > 0 and 0 or 2) end end
	put("super", M, M, r:NextInteger(0, 3))
end
function LAY.office(put, r)
	side(put, "bc", 1, 47, -122) side(put, "bc", 3, 47, 122)
	side(put, "ofis", 1, 37, 110) side(put, "ofis", 3, 37, -110)
	if r:NextNumber() < 0.5 then side(put, "ofis", 2, 37, 10) else side(put, "otel", 4, 35, 0) end
end
function LAY.sky(put, r)
	local k = weigh(r, { "neba", 3, "nebd", 2, "nebb", 3 })
	put(k, M, M, r:NextInteger(0, 3))
	corner(put, "bc", 3, 60) corner(put, "bc", 1, 60)
	side(put, "ofis", 1, 37, -112) side(put, "ofis", 3, 37, 112)
end
function LAY.sky2(put, r)
	put("nebc", 72, 60, 2) put("nebe", 304, 304, 0) put(r:NextNumber() < 0.5 and "nebb" or "nebe", 66, 306, 1)
	side(put, "otel", 4, 35, -70)
	put("fontan", M, M, 0)
end
function LAY.mall(put, r)
	side(put, "mall", 1, 72, 40)
	for i = 0, 2 do for j = 0, 9 do if r:NextNumber() < 0.45 then put("avto", 60 + j * 26, 40 + i * 52, 1 + r:NextInteger(0, 1) * 2) end end end
	put("bill", 60, 338, 0) put("bus", 330, 60, 1)
end
function LAY.garage(put, r)
	put("gar", 80, 76, 2) put("gar", 288, 292, 0)
	side(put, "ofis", 1, 37, -100)
	for i = 0, 1 do for j = 0, 5 do if r:NextNumber() < 0.5 then put("avto", 190 + j * 26, 40 + i * 52, 1 + r:NextInteger(0, 1) * 2) end end end
end
function LAY.school(put, r)
	put("shkola", M, 100, 0) put("pgo", 80, 210, 0) put("pgo", 140, 210, 2)
	side(put, "khr5", 1, 31, -91) side(put, "khr5", 1, 31, 91)
	for i = 0, 3 do put("ograda", 60 + i * 80, 16, 0, 0) end
end
function LAY.clinic(put, r)
	put("boln", M, 100, 0) put("boln", M, 300, 0)
	put("avto", 60, 200, 0) put("avto", 90, 200, 0) put("gruz", 290, 200, 0)
end
function LAY.museum(put, r)
	put("muzei", M, 120, 0) put("pam", 100, 260, 0) put("fontan", 270, 260, 0)
	side(put, "stal", 3, 33, 0)
end
function LAY.cinema(put, r)
	put("kino", M, 90, 0) put("fontan", M, 230, 0) put("bill", 60, 300, 0) put("bill", 300, 300, 0)
	side(put, "ofis", 2, 37, 0) side(put, "stal", 4, 33, 0)
end
function LAY.square(put, r)
	put(r:NextNumber() < 0.5 and "pam" or "fontan", M, M, 0)
	put("kiosk", 60, 60, 2) put("kiosk", 308, 60, 2) put("kiosk", 60, 308, 0) put("kiosk", 308, 308, 0)
	for i = 0, 3 do put("barik", 110 + i % 2 * 148, 110 + i // 2 * 148, r:NextInteger(0, 3)) end
end
function LAY.station(put, r)
	put("vokzal", M, 52, 0) side(put, "stal", 2, 33, 60) side(put, "stal", 4, 33, 60)
	put("bus", 90, 150, 0) put("bus", 150, 150, 0) put("ostan", 120, 134, 0) put("metro", 290, 150, 0)
	for i, p in { { 130, 210 }, { 238, 210 }, { 184, 250 }, { 184, 140 } } do put("barik", p[1], p[2], i % 2) end
end
function LAY.park(put, r)
	put(r:NextNumber() < 0.5 and "pam" or "fontan", M, M, 0)
	put("kiosk", 40, M, 1) put("kiosk", 328, M, 3)
	if r:NextNumber() < 0.5 then put("pgo", 80, 80, 0) end
end
function LAY.stadium(put, r)
	put("trib", M, 59, 0) put("trib", M, 309, 2) -- по бокам открыто: на поле заезжают танки
	put("tribu", 59, 59, 0) put("tribu", 309, 59, 1) put("tribu", 309, 309, 2) put("tribu", 59, 309, 3)
	for i, p in { { 150, 160 }, { 218, 160 }, { 150, 208 }, { 218, 208 } } do put("barik", p[1], p[2], i % 2) end
end
function LAY.plant(put, r)
	put("fab", 90, 54, 2) put("fab", 278, 54, 2) put("sklad", 80, 322, 0) put("fab", 280, 312, 0)
	put("truba", 184, 140, 0) if r:NextNumber() < 0.5 then put("truba", 220, 140, 0) end
	for i = 0, 3 do put("kont", 60 + i * 60, 210, r:NextInteger(0, 1)) end
	put("gruz", 120, 170, 0) put("gruz", 300, 170, 1)
end
function LAY.power(put, r)
	put("gradi", 64, 74, 0) put("gradi", 180, 74, 0) put("truba", 270, 60, 0) put("truba", 320, 60, 0)
	put("fab", 270, 200, 3) put("sklad", 90, 316, 0) put("sklad", 250, 316, 0) put("kont", 60, 200, 1)
end
function LAY.depot(put, r)
	put("sklad", 80, 50, 2) put("sklad", 236, 50, 2) put("sklad", 80, 318, 0) put("sklad", 236, 318, 0)
	for i = 0, 9 do if r:NextNumber() < 0.75 then put("kont", 40 + i % 5 * 56, 150 + i // 5 * 64, r:NextInteger(0, 1)) end end
	for i = 0, 2 do put("gruz", 336, 60 + i * 60, 1) end
end
function LAY.site(put, r)
	put("stroika", 80, 60, 2) put("kran", 90, 112, 0) put("stroika", 280, 300, 0)
	put("kont", 60, 200, 0) put("kont", 60, 250, 0) put("gruz", 200, 180, 1) put("gruz", 130, 220, 0)
	for i = 0, 7 do if r:NextNumber() < 0.8 then put("ograda", 28 + i * 44, 362, 0) put("ograda", 6, 28 + i * 44, 1) end end
end
function LAY.waste(put, r)
	for i = 1, 5 do put("kont", r:NextInteger(40, 320), r:NextInteger(40, 320), r:NextInteger(0, 3)) end
	for i = 1, 4 do put("avto", r:NextInteger(40, 320), r:NextInteger(40, 320), r:NextInteger(0, 3), 9) end
	for i = 0, 7 do if r:NextNumber() < 0.6 then put("ograda", 28 + i * 44, 6, 0) put("ograda", 28 + i * 44, 362, 0) end end
	put("barik", 184, 184, 0)
end
function LAY.fuel(put, r)
	put("azs", 70, 50, 2) put("super", 290, 60, 2) side(put, "sklad", 1, 46, -80) side(put, "sklad", 1, 46, 80)
	for j = 0, 6 do if r:NextNumber() < 0.5 then put("avto", 70 + j * 32, 200, 1) end end
end

-- ---------- весь план ----------
-- add(вид, seed, x, z середина, поворот, высота, вариант) заносит постройку в Map.Items
function City.plan(seed: number, add: any, size: { [string]: Vector3 }, count: { [string]: number })
	City.seed = seed
	table.clear(City.Blocks) table.clear(City.Tiles)
	local floorY = floor(CG.WALK)
	local function put(q: Block?, r: Random, kind: string, x: number, z: number, rot: number, var: number?)
		local s = size[kind]
		if not s then return end
		local w, d = s.X, s.Z
		if rot % 2 == 1 then w, d = d, w end
		if q then
			for _, e in q.rects do if x - w / 2 < e[3] - 1 and x + w / 2 > e[1] + 1 and z - d / 2 < e[4] - 1 and z + d / 2 > e[2] + 1 then return end end -- место занято
			table.insert(q.rects, { x - w / 2, z - d / 2, x + w / 2, z + d / 2 })
		end
		add(kind, r:NextInteger(1, 9999), x, z, rot, floorY, var or r:NextInteger(0, count[kind] - 1))
	end
	for bx = 0, N - 1 do
		for bz = 0, N - 1 do
			local px, pz = bx * 2 + 1, bz * 2 + 1
			local x0, z0 = CG.from(px), CG.from(pz)
			if CG.River[px * 128 + pz] or CG.inBase(x0 + M, z0 + M) then continue end
			local r = Random.new(seed * 7919 + bx * 64 + bz)
			local kind = choose(r, bx, bz)
			local t = TILE[kind]
			local q: Block = { kind = kind, tile = t[1], var = r:NextInteger(0, t[2] - 1), rot = r:NextInteger(0, 3), x = x0, z = z0, rects = {} }
			if kind == "stadium" or kind == "station" then q.rot = 0 end
			City.Blocks[bx * 64 + bz] = q
			LAY[kind](function(k, x, z, rot, var) put(q, r, k, x0 + x, z0 + z, rot, var) end, r)
		end
	end
	-- мосты и плитки. Полосы улиц: машины у тротуаров, остановки
	for px = 0, N * 2 do
		for pz = 0, N * 2 do
			local x0, w = CG.from(px)
			local z0, d = CG.from(pz)
			local mx, mz = x0 + w / 2, z0 + d / 2
			if CG.inBase(mx, mz) then continue end
			local river = CG.River[px * 128 + pz]
			local function tile(kind: string, var: number, rot: number) table.insert(City.Tiles, { kind = kind, var = var, rot = rot, x = x0, z = z0 }) end
			if px % 2 == 1 and pz % 2 == 1 then
				if river then tile(river[1] == 3 and "rekau" or "reka", river[1] == 3 and 0 or floor(hash(px, pz, 3) * 2), river[1] == 3 and river[2] or river[1] - 1)
				else local q = City.Blocks[px // 2 * 64 + pz // 2] tile(q.tile, q.var, q.rot) end
				continue
			end
			if px % 2 == 0 and pz % 2 == 0 then
				local a, b = px % 8 == 0, pz % 8 == 0
				if a and b then tile("perekbb", 0, 0) elseif a or b then tile("perekb", 0, b and 1 or 0) else tile("perek", floor(hash(px, pz, 1) * 2), floor(hash(px, pz, 2) * 4)) end
				continue
			end
			local along = px % 2 == 1 -- улица вдоль x
			local wide = (along and pz or px) % 8 == 0
			if river then
				tile(wide and "rekagb" or "rekag", 0, along and 0 or 1)
				local k = wide and "mostb" or "most"
				if size[k] then add(k, 1, mx, mz, along and 0 or 1, CG.Y - 26, 0) end
				continue
			end
			tile(wide and "prosp" or "ulica", floor(hash(px, pz, 4) * (wide and 2 or 3)), along and 0 or 1)
			local r = Random.new(seed * 104729 + px * 128 + pz)
			local half = (wide and 52 or 28)
			-- t вдоль улицы от середины, s поперёк: плюс это +z у улицы вдоль x и -x у улицы вдоль z (правая сторона для едущего в плюс)
			local function on(kind: string, t: number, s: number, rot: number, var: number?)
				if along then put(nil, r, kind, mx + t, mz + s, rot, var) else put(nil, r, kind, mx - s, mz + t, rot + 1, var) end
			end
			local near = max(abs(mx), abs(mz))
			local n = near < 4200 and r:NextInteger(0, 3) or r:NextInteger(0, 2)
			for i = 1, n do
				local s = r:NextInteger(0, 1) * 2 - 1
				local t = (i - (n + 1) / 2) * (300 / max(n, 1)) * 0.9 + r:NextInteger(-16, 16)
				local k = r:NextNumber()
				local what = k < 0.86 and "avto" or k < 0.93 and "gruz" or "bus"
				on(what, t, s * (half - (what == "avto" and 6 or 7)), s > 0 and 2 or 0)
			end
			if wide and r:NextNumber() < 0.5 then local s = r:NextInteger(0, 1) * 2 - 1 on("ostan", r:NextInteger(-90, 90), s * (half + 6), s > 0 and 2 or 0) end
			if r:NextNumber() < 0.06 then on("barik", r:NextInteger(-110, 110), r:NextInteger(-12, 12), 1) end
			if near < 5000 and r:NextNumber() < 0.14 then local s = r:NextInteger(0, 1) * 2 - 1 on("kiosk", r:NextInteger(-120, 120), s * (half + 6), s > 0 and 2 or 0) end
		end
	end
end

-- ---------- земля ----------
local GREEN = { dvor = true, park = true, sport = true }
-- чем покрыта точка города, nil: решает обычная карта (базы и холмы за городом)
function City.cover(x: number, z: number): string?
	local d = CG.deep(x, z)
	if d and d > 24 then return d >= 52 and "bed" or "rock" end
	if abs(x) >= CG.EDGE or abs(z) >= CG.EDGE or CG.inBase(x, z) then return nil end
	if d then return "yard" end
	local px, ox = CG.part(x)
	local pz, oz = CG.part(z)
	if px % 2 == 1 and pz % 2 == 1 then
		local q = City.Blocks[px // 2 * 64 + pz // 2]
		if not q then return "yard" end
		if q.tile == "pust" then return "bare" end
		return GREEN[q.tile] and ox > 10 and ox < 358 and oz > 10 and oz < 358 and "main" or "yard"
	end
	if CG.height(x, z) == CG.Y then return "road" end
	if px % 8 == 0 and abs(ox - 64) < 10 and pz % 2 == 1 or pz % 8 == 0 and abs(oz - 64) < 10 and px % 2 == 1 then return "main" end
	return "yard"
end
-- можно ли ставить своё (трава, столбы, пожарища карты): в городе всё расставлено планом
function City.free(x: number, z: number, gap: number): boolean
	local e = CG.EDGE + gap
	if abs(x) < e and abs(z) < e then return gap <= 2 or CG.inBase(x, z) end -- 2: спрашивают про траву
	local d = CG.deep(x, z)
	return not (d and d > 0)
end

-- ---------- фонари, деревья, скамейки ----------
local C = 36 -- клетка MapProps
-- линия столбов в клетке: место, номер полосы, сторона (-1 у начала полосы, 0 газон проспекта, 1 у конца)
local function line(u: number): (number?, number, number)
	local p, o = CG.part(u)
	if p % 2 == 1 then
		if B - o + 9.5 < C then return u + B - o + 9.5, p + 1, -1 end
		return nil, 0, 0
	end
	local w = p % 8 == 0 and 128 or 80
	if o <= 9.5 then return u + 9.5 - o, p, -1 end
	if w == 128 and o <= 64 and o + C > 64 then return u + 64 - o, p, 0 end
	if o <= w - 9.5 and o + C > w - 9.5 then return u + w - 9.5 - o, p, 1 end
	return nil, 0, 0
end
local TREES = { "lipa", "klen", "topol" }
local HALF = math.pi / 2
-- что стоит в клетке (ix, iz), для MapProps.at
function City.props(ix: number, iz: number, key: number, kinds: any): any
	local x0, z0 = ix * C, iz * C
	local cx, cz = x0 + 18, z0 + 18
	if max(abs(cx), abs(cz)) > CG.EDGE - 20 then
		-- за городом рощи на холмах
		if max(abs(cx), abs(cz)) < CG.EDGE + 90 or hash(ix, iz, 21) > 0.18 + 0.4 * math.noise(cx / 700, cz / 700, 3) then return nil end
		local d = CG.deep(cx, cz)
		if d and d > 0 then return nil end
		local k = hash(ix, iz, 22) < 0.5 and "oak" or "birch"
		local q = kinds[k]
		if not q then return nil end
		return { key = key, kind = k, var = floor(hash(ix, iz, 23) * q.n), x = x0 + 4 + hash(ix, iz, 24) * 28, y = 0, z = z0 + 4 + hash(ix, iz, 25) * 28, s = 0.85 + hash(ix, iz, 26) * 0.4, rot = hash(ix, iz, 27) * 6.28 }
	end
	if CG.inBase(cx, cz) then return nil end
	local lx, px, sx = line(x0)
	local lz, pz, sz = line(z0)
	local kind, x, z, rot, s, var = nil :: string?, 0, 0, 0, 1, nil :: number?
	if lx or lz then
		if lx and lz then
			if sx == 0 or sz == 0 or CG.inBase(lx, lz) then return nil end
			-- угол перекрёстка: светофор лицом навстречу машинам
			kind, x, z = "svet", lx, lz
			rot = sx == sz and (sx < 0 and math.pi or 0) or (sx < 0 and -HALF or HALF)
			if px % 8 ~= 0 and pz % 8 ~= 0 and hash(px, pz, 5) < 0.4 then kind = "znak" end
		else
			local u = lx and cz or cx -- вдоль улицы
			local q, o = CG.part(u)
			if q % 2 == 0 or o < 10 or o > B - 10 then return nil end
			local p, sd = lx and px or pz, lx and sx or sz
			local cell = lx and p * 128 + q or q * 128 + p
			local wet = CG.River[cell]
			if wet then return nil end -- на мостах фонари свои
			local n = lx and iz or ix
			x, z = lx or cx, lz or cz
			if sd == 0 then
				if n % 2 == 0 then kind = "fonarb" rot = lx and HALF or 0
				else kind = hash(ix, iz, 6) < 0.5 and "kust" or "klumba" end
			elseif n % 2 == 0 then
				kind = "fonar"
				rot = lx and (sd < 0 and HALF or -HALF) or (sd < 0 and 0 or math.pi)
			else
				local style, k = hash(cell, 7, 7), hash(ix, iz, 8)
				if style < 0.62 and k < 0.8 then kind, s, rot = TREES[1 + floor(style / 0.62 * 3)], 0.8 + k * 0.25, k * 6.28
				elseif k < 0.25 then kind = "skam" rot = lx and (sd < 0 and -HALF or HALF) or (sd < 0 and math.pi or 0)
				elseif k < 0.45 then kind = "klumba"
				elseif k < 0.53 then kind = "znak" rot = lx and (sd < 0 and math.pi or 0) or (sd < 0 and -HALF or HALF) end
			end
		end
	else
		local a, ox = CG.part(cx)
		local b, oz = CG.part(cz)
		if a % 2 == 0 or b % 2 == 0 then return nil end
		if CG.River[a * 128 + b] then return nil end
		local q = City.Blocks[a // 2 * 64 + b // 2]
		if not q then return nil end
		local t, k = q.tile, hash(ix, iz, 9)
		local dens = t == "park" and 0.72 or t == "dvor" and 0.5 or t == "sport" and 0.35 or t == "delo" and 0.4 or t == "plosh" and 0.3 or t == "pust" and 0.15 or 0.08
		if k > dens then return nil end
		x, z = x0 + 6 + hash(ix, iz, 10) * 24, z0 + 6 + hash(ix, iz, 11) * 24
		k /= dens
		if t == "sport" and ox > 90 and ox < 278 and oz > 90 and oz < 278 then return nil end
		if t == "delo" or t == "plosh" then
			if t == "plosh" and (ox > 70 and ox < 298 and oz > 70 and oz < 298) then return nil end
			kind = k < 0.35 and "klumba" or k < 0.6 and "skam" or k < 0.8 and "topol" or "kust"
		elseif t == "prom" or t == "stoyan" then kind = "topol"
		elseif t == "pust" then kind = "kust"
		else kind = k < 0.12 and "skam" or k < 0.3 and "kust" or TREES[1 + floor(hash(ix, iz, 12) * 3)] end
		rot = floor(hash(ix, iz, 13) * 4) * HALF
		if kind == "lipa" or kind == "klen" or kind == "topol" then rot, s = hash(ix, iz, 13) * 6.28, 0.8 + hash(ix, iz, 14) * 0.35 end
		if x < q.x + 4 or x > q.x + B - 4 or z < q.z + 4 or z > q.z + B - 4 then return nil end
		local g = (kind == "lipa" or kind == "klen" or kind == "topol") and 7 or 5
		for _, e in q.rects do if x > e[1] - g and x < e[3] + g and z > e[2] - g and z < e[4] + g then return nil end end
	end
	local q = kind and kinds[kind]
	if not q then return nil end
	return { key = key, kind = kind, var = var or floor(hash(ix, iz, 15) * q.n), x = x, y = 0, z = z, s = s, rot = rot }
end
return City
