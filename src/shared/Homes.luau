--!native
--!strict
-- Чертежи домов. Один и тот же seed всегда даёт один и тот же дом.
local Vox = require(script.Parent.Vox)
local ID = Vox.id
local Homes = {}

local FH = 13 -- высота этажа в кубиках (3,6 м)
local M = 3 -- поля вокруг дома под карниз, крыльцо и балкон

function Homes.house(seed: number): Vox.Body
	local rng = Random.new(seed)
	local w, d = rng:NextInteger(38, 50), rng:NextInteger(30, 36)
	local floors = rng:NextInteger(2, 3)
	local rh = (d + 4) // 2 + 1
	local nx, nz = w + M * 2, d + M * 2
	local ny = 2 + floors * FH + rh + 5
	local b = Vox.new(nx, ny, nz)
	local function F(x0, y0, z0, x1, y1, z1, m) Vox.fill(b, x0 + M, y0, z0 + M, x1 + M, y1, z1 + M, m) end
	local BR, PL, CO, TR, FL, WD, GL, RF = ID.brick, ID.plaster, ID.concrete, ID.trim, ID.floor, ID.wood, ID.glass, ID.roof
	-- основание
	F(-1, 0, -1, w, 1, d, CO)
	-- окно в стене: side 1 z=0, 2 z=d-1, 3 x=0, 4 x=w-1
	local function hole(side: number, a: number, y: number, ww: number, hh: number, glass: boolean)
		local function P(a0, ya, a1, yb, depth, m)
			if side == 1 then F(a0, ya, depth, a1, yb, depth, m)
			elseif side == 2 then F(a0, ya, d - 1 - depth, a1, yb, d - 1 - depth, m)
			elseif side == 3 then F(depth, ya, a0, depth, yb, a1, m)
			else F(w - 1 - depth, ya, a0, w - 1 - depth, yb, a1, m) end
		end
		P(a - 1, y - 1, a + ww, y + hh, 0, TR) -- рамка
		if glass then P(a - 1, y - 1, a + ww, y - 1, -1, TR) end -- подоконник наружу
		P(a, y, a + ww - 1, y + hh - 1, 0, glass and GL or 0)
		P(a, y, a + ww - 1, y + hh - 1, 1, 0)
		if glass then
			P(a + ww // 2, y, a + ww // 2, y + hh - 1, 0, TR)
			P(a, y + hh * 2 // 3, a + ww - 1, y + hh * 2 // 3, 0, TR)
		end
	end
	for f = 0, floors - 1 do
		local y = 2 + f * FH
		local t = y + FH - 1 -- перекрытие
		-- стены: снаружи кирпич, внутри штукатурка
		F(0, y, 0, w - 1, t, d - 1, BR)
		F(1, y, 1, w - 2, t, d - 2, PL)
		F(2, y, 2, w - 3, t - 1, d - 3, 0)
		F(2, t, 2, w - 3, t, d - 3, FL)
		-- пояс между этажами и углы
		F(-1, t, -1, w, t, -1, TR) F(-1, t, d, w, t, d, TR)
		F(-1, t, -1, -1, t, d, TR) F(w, t, -1, w, t, d, TR)
		for _, c in { { 0, 0 }, { w - 2, 0 }, { 0, d - 2 }, { w - 2, d - 2 } } do F(c[1], y, c[2], c[1] + 1, t - 1, c[2] + 1, TR) end
		-- перегородка с проходом
		local px = w // 2 + rng:NextInteger(-4, 4)
		F(px, y, 2, px, t - 1, d - 3, PL)
		F(px, y, d // 2 - 4, px, y + 7, d // 2, 0)
		-- окна
		local door = w // 2 - 2 + (px > w // 2 and -6 or 6)
		for a = 5, w - 10, 9 do
			if not (f == 0 and math.abs(a - door) < 7) then hole(1, a, y + 4, 5, 6, true) end
			if a > 18 or f > 0 then hole(2, a, y + 4, 5, 6, true) end
		end
		for a = 6, d - 11, 10 do
			hole(3, a, y + 4, 5, 6, true)
			hole(4, a, y + 4, 5, 6, true)
		end
		if f == 0 then
			hole(1, door, y, 5, 9, false)
			F(door - 1, y - 1, 0, door + 5, y - 1, 1, CO)
			F(door - 2, 0, -3, door + 6, 0, -2, CO) F(door - 2, 0, -1, door + 6, 1, -1, CO) -- ступени крыльца
			F(door, y, 2, door, y + 7, 6, ID.door) -- открытая дверь
		else -- балкон
			local a = door
			hole(1, a, y, 5, 9, false)
			F(a - 3, y - 1, -3, a + 7, y - 1, -1, CO)
			F(a - 3, y, -3, a + 7, y + 3, -3, ID.metal) F(a - 2, y, -3, a + 6, y + 2, -3, 0)
			for i = a - 1, a + 6, 2 do F(i, y, -3, i, y + 2, -3, ID.metal) end
			F(a - 3, y, -3, a - 3, y + 3, -1, ID.metal) F(a + 7, y, -3, a + 7, y + 3, -1, ID.metal)
		end
		-- мебель
		local tx, tz = rng:NextInteger(px + 4, w - 12), rng:NextInteger(5, 9)
		F(tx, y + 3, tz, tx + 6, y + 3, tz + 4, WD)
		for _, c in { { 0, 0 }, { 6, 0 }, { 0, 4 }, { 6, 4 } } do F(tx + c[1], y, tz + c[2], tx + c[1], y + 2, tz + c[2], WD) end
		F(px + 1, y, 14, px + 3, y + 7, 19, WD) F(px + 2, y + 1, 15, px + 3, y + 3, 18, 0) F(px + 2, y + 5, 15, px + 3, y + 6, 18, 0)
	end
	-- лестница вдоль задней стены, под ней пусто
	for f = 0, floors - 2 do
		local y = 2 + f * FH
		local x0 = 4
		F(x0 + 1, y + FH - 1, d - 6, x0 + FH - 1, y + FH - 1, d - 3, 0)
		for i = 0, FH - 1 do F(x0 + i, y + math.max(i - 1, 0), d - 6, x0 + i, y + i, d - 3, WD) end
	end
	-- крыша
	local y = 2 + floors * FH
	local half = (d + 4) // 2
	for i = 0, half do
		F(-2, y + i - 1, -2 + i, w + 1, y + i, -2 + i, RF)
		F(-2, y + i - 1, d + 1 - i, w + 1, y + i, d + 1 - i, RF)
		if i >= 2 then
			F(0, y, -2 + i, 1, y + i - 2, d + 1 - i, BR) F(w - 2, y, -2 + i, w - 1, y + i - 2, d + 1 - i, BR)
		end
	end
	F(-2, y - 1, -2, w + 1, y - 1, -2, TR) F(-2, y - 1, d + 1, w + 1, y - 1, d + 1, TR)
	F(0, y + 3, d // 2 - 2, 1, y + 6, d // 2 + 1, 0) F(0, y + 3, d // 2 - 2, 0, y + 6, d // 2 + 1, GL)
	local cx = rng:NextInteger(8, w - 12)
	F(cx, y, d // 2 - 7, cx + 3, y + half + 2, d // 2 - 4, ID.brick2)
	F(cx + 1, y + 1, d // 2 - 6, cx + 2, y + half + 2, d // 2 - 5, 0)
	return b
end

-- дозорная вышка: удобно подрубать ноги
function Homes.tower(seed: number): Vox.Body
	local b = Vox.new(22, 62, 22)
	local function F(x0, y0, z0, x1, y1, z1, m) Vox.fill(b, x0, y0, z0, x1, y1, z1, m) end
	for _, c in { { 3, 3 }, { 16, 3 }, { 3, 16 }, { 16, 16 } } do
		F(c[1] - 1, 0, c[2] - 1, c[1] + 3, 1, c[2] + 3, ID.concrete)
		F(c[1], 2, c[2], c[1] + 2, 41, c[2] + 2, ID.wood)
	end
	for y = 12, 34, 11 do
		F(3, y, 4, 18, y + 1, 4, ID.wood) F(3, y, 17, 18, y + 1, 17, ID.wood)
		F(4, y, 3, 4, y + 1, 18, ID.wood) F(17, y, 3, 17, y + 1, 18, ID.wood)
	end
	F(0, 42, 0, 21, 43, 21, ID.floor)
	F(0, 44, 0, 21, 47, 21, ID.wood) F(1, 44, 1, 20, 47, 20, 0)
	for _, c in { { 0, 0 }, { 20, 0 }, { 0, 20 }, { 20, 20 } } do F(c[1], 44, c[2], c[1] + 1, 54, c[2] + 1, ID.wood) end
	for i = 0, 5 do F(i * 2, 54 + i, i * 2, 21 - i * 2, 55 + i, 21 - i * 2, ID.roof) end
	F(9, 44, 0, 13, 47, 0, 0)
	F(10, 2, 1, 12, 43, 1, ID.metal) -- лестница снаружи
	for y = 3, 42, 2 do F(11, y, 1, 11, y, 1, 0) end
	return b
end

-- бетонный забор
function Homes.wall(seed: number): Vox.Body
	local b = Vox.new(40, 14, 3)
	Vox.fill(b, 0, 0, 0, 39, 1, 2, ID.concrete)
	Vox.fill(b, 0, 2, 1, 39, 12, 1, ID.concrete)
	for x = 0, 39, 13 do Vox.fill(b, x, 2, 0, math.min(x + 1, 39), 13, 2, ID.trim) end
	return b
end

Homes.Kinds = { house = Homes.house, tower = Homes.tower, wall = Homes.wall }

return Homes
