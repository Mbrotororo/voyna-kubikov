--!strict
-- Т-90М. Корпус 6,9 на 3,8 метра, пушка 125 мм, динамическая защита, решётки, дистанционный пулемёт.
local Kit = require(script.Parent.Parent.Kit)
local C = Color3.fromRGB
local M = Enum.Material

local G, D, S, T, T2, W, RB, ST, GL, E, E2, E3, GR, LOG, LAMP, SL, RED, BLK, LB = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19
local pal: { [number]: Kit.Paint } = {
	[G] = { c = C(98, 108, 68) }, [D] = { c = C(60, 70, 46) }, [S] = { c = C(152, 134, 94) },
	[T] = { c = C(46, 44, 42) }, [T2] = { c = C(66, 62, 57) }, [W] = { c = C(80, 90, 58) }, [RB] = { c = C(32, 32, 35) },
	[ST] = { c = C(104, 106, 110) }, [GL] = { c = C(70, 150, 176), m = M.Glass, r = 0.25 },
	[E] = { c = C(114, 122, 80) }, [E2] = { c = C(72, 82, 54) }, [E3] = { c = C(164, 146, 104) },
	[GR] = { c = C(38, 40, 36) }, [LOG] = { c = C(128, 90, 56) }, [LAMP] = { c = C(255, 238, 190), m = M.Neon },
	[SL] = { c = C(86, 92, 70) }, [RED] = { c = C(176, 40, 34) }, [BLK] = { c = C(18, 18, 20) }, [LB] = { c = C(140, 104, 66) },
	[Kit.CORE] = { c = C(74, 72, 68) },
}
local CAMO = { [G] = { D, S }, [E] = { E2, E3 } }

-- гусеница сбоку: внутри ли точка
local function track(z: number, y: number): boolean
	if (z - 11) ^ 2 + (y - 6.2) ^ 2 < 21.5 or (z - 66) ^ 2 + (y - 6.2) ^ 2 < 21.5 then return true end
	if y < 0 or y > 10.8 or z < 7.5 or z > 69.5 then return false end
	if y < 3 then return z > 16 - y * 2.8 and z < 61 + y * 2.8 end
	return z > 11 and z < 66
end
local WHEELS = { 17.5, 26.1, 34.7, 43.3, 51.9, 60.5 }

local function hull(): Kit.Kit
	local k = Kit.new(40, 17, 80)
	-- гусеницы и катки
	for _, w in WHEELS do k:disk(2, 6, 4.9, w, 4.05, 0.72, 0.32) end
	k:disk(3, 6, 6.2, 11, 3.1, 0.8, 0.4) k:disk(3, 6, 6.2, 66, 3.1, 0.8, 0.4)
	k:eachPair(2, 7, 0, 10, 5, 72, function(x, y, z)
		local cy, cz = y + 0.5, z + 0.5
		if not track(cz, cy) then return nil end
		local edge = false
		for _, o in { { 1.3, 0 }, { -1.3, 0 }, { 0, 1.3 }, { 0, -1.3 }, { 0.95, 0.95 }, { -0.95, 0.95 }, { 0.95, -0.95 }, { -0.95, -0.95 } } do
			if not track(cz + o[1], cy + o[2]) then edge = true break end
		end
		if edge then
			local s = (z < 10 or z > 67) and y or z
			return s % 3 == 0 and T2 or T
		end
		for _, w in WHEELS do
			local r = math.sqrt((cz - w) ^ 2 + (cy - 4.9) ^ 2)
			if r < 4.05 then
				if r < 1.3 then return ST end
				if x == 2 then return nil end
				if r > 3.0 then return RB end
				return (x == 3 and r > 1.3 and r < 2.1) and D or W
			end
		end
		local a = math.sqrt((cz - 11) ^ 2 + (cy - 6.2) ^ 2)
		local b = math.sqrt((cz - 66) ^ 2 + (cy - 6.2) ^ 2)
		if x > 2 and (a < 3.1 or b < 3.1) then return (a < 1.2 or b < 1.2) and ST or W end
		return x == 7 and GR or nil
	end)
	-- корпус: нижний лист, скошенный лоб, корма
	k:each(8, 31, 3, 13, 5, 73, function(_, y, z)
		local f = y <= 7 and 5 + (7 - y) * 1.3 or 5 + (y - 7) * 2.3
		local r = y >= 6 and 73 or 73 - (6 - y) * 1.5
		if z < f or z > r then return nil end
		return y <= 7 and D or G
	end)
	k:box(9, 30, 3, 5, 5, 6, SL) -- отвал для самоокапывания
	k:pair(11, 12, 5, 6, 3, 5, ST) -- крюки
	-- полки над гусеницами
	k:pair(1, 7, 11, 12, 6, 73, G)
	k:pair(1, 7, 8, 11, 4, 6, RB)
	k:pair(1, 7, 9, 11, 73, 74, RB)
	-- динамическая защита на лбу: плитки по скату
	k:each(9, 30, 8, 15, 6, 18, function(x, y, z, o)
		local top = math.floor(7 + (z - 5) / 2.3) + 1
		if y ~= top or o ~= 0 then return nil end
		if x >= 17 and x <= 22 and z >= 15 then return nil end
		if (x - 9) % 6 == 5 or (30 - x) % 6 == 5 or z == 11 then return nil end
		return E
	end)
	-- люк механика
	k:box(17, 22, 14, 14, 19, 23, D) k:box(18, 21, 14, 14, 20, 22, G) k:box(18, 21, 14, 14, 18, 18, GL)
	-- фары с решёткой
	k:pair(3, 5, 13, 14, 9, 11, D) k:pair(3, 5, 13, 14, 9, 9, LAMP) k:pair(2, 2, 13, 15, 8, 9, ST) k:pair(6, 6, 13, 15, 8, 9, ST) k:pair(2, 6, 15, 15, 8, 9, ST)
	-- борта: блоки защиты, потом экран, потом решётка
	k:eachPair(0, 1, 6, 13, 9, 45, function(x, y, z)
		local gz, gy = (z - 9) % 7 == 6, y == 10
		if gz or gy then return x == 1 and D or nil end
		if y == 6 then return x == 1 and RB or nil end
		return E
	end)
	k:eachPair(1, 1, 6, 13, 46, 60, function(_, y, z) return y <= 6 and RB or (z - 46) % 5 == 4 and D or G end)
	k:eachPair(0, 0, 7, 13, 60, 73, function(_, y, z) return (y % 2 == 1 or z == 60 or z == 66 or z == 73) and SL or nil end)
	-- ящики на полках
	for i, z in { 20, 28, 37 } do
		local l = i == 1 and 6 or 7
		k:pair(1, 6, 13, 14, z, z + l - 1, i % 2 == 0 and E or G)
		k:pair(2, 2, 14, 14, z + 1, z + 1, ST) k:pair(2, 2, 14, 14, z + l - 2, z + l - 2, ST)
	end
	k:pair(1, 6, 13, 13, 46, 71, G)
	-- моторный отсек
	k:each(9, 30, 13, 13, 50, 72, function(x, _, z)
		if x == 9 or x == 30 or x == 19 or x == 20 or z == 50 or z == 60 or z == 72 then return G end
		return z % 2 == 0 and GR or D
	end)
	k:pair(10, 13, 14, 14, 52, 55, G)
	k:box(0, 2, 8, 12, 54, 59, ST) k:box(0, 0, 9, 11, 55, 58, GR) -- выхлоп слева
	-- корма: бочки, бревно, фонари, трос
	for _, x0 in { 5, 21 } do
		k:cylX(12.5, 77, 3.05, x0, x0 + 13, G)
		k:cylX(12.5, 77, 3.05, x0 + 3, x0 + 3, ST) k:cylX(12.5, 77, 3.05, x0 + 10, x0 + 10, ST)
		k:cylX(12.5, 77, 1.1, x0, x0, D) k:cylX(12.5, 77, 1.1, x0 + 13, x0 + 13, D)
	end
	k:cylX(7, 75.5, 1.7, 4, 35, LOG) k:cylX(7, 75.5, 0.8, 4, 4, LB) k:cylX(7, 75.5, 0.8, 35, 35, LB)
	k:box(9, 9, 5, 9, 74, 77, ST) k:box(30, 30, 5, 9, 74, 77, ST)
	k:pair(3, 3, 12, 12, 74, 74, RED)
	k:pair(8, 8, 14, 14, 26, 49, ST)
	return k
end

-- половина ширины башни на расстоянии z от оси
local PLAN = { { -20, 3 }, { -18, 6 }, { -10, 14 }, { -4, 17.4 }, { 4, 17.8 }, { 12, 16 }, { 15, 13.6 }, { 29, 13.2 } }
local function wide(z: number): number
	if z < PLAN[1][1] or z > PLAN[#PLAN][1] then return -1 end
	for i = 2, #PLAN do
		local a, b = PLAN[i - 1], PLAN[i]
		if z <= b[1] then return a[2] + (b[2] - a[2]) * (z - a[1]) / (b[1] - a[1]) end
	end
	return -1
end
local RZ = 26 -- ось башни в её сетке

-- наклон лба двумя ярусами блоков, корма наклонена плавно
local function Z0(y: number, Z: number): number
	if Z < 5 then return y >= 6 and 0.72 or y >= 3 and 0.3 or 0 end
	return (y - 1) / 7
end
local function turret(): Kit.Kit
	local k = Kit.new(40, 18, 60)
	k:cylY(20, RZ, 11, 0, 0, GR)
	k:each(0, 39, 1, 8, 0, 59, function(x, y, z)
		local X, Z = math.abs(x + 0.5 - 20), z + 0.5 - RZ
		local t = Z0(y, z + 0.5 - RZ)
		if Z > 15 and y < 2 then return nil end
		local front = Z < 5
		local back = front and 7 * t or 0
		local w = wide(Z - back * (Z < -6 and 1 or 0)) - (front and 3.6 * t or 1.4 * t) - (y == 1 and 1.2 or 0)
		if X > w then return nil end
		if front then return E end
		return G
	end)
	-- швы между блоками защиты
	k:each(0, 39, 1, 8, 0, 59, function(x, y, z, o)
		if o == 0 or not k:open(x, y, z) then return nil end
		local X, Z = math.abs(x + 0.5 - 20), z + 0.5 - RZ
		if Z < 5 then
			if y == 5 and k:get(x, y + 1, z) ~= 0 then return D end
			local u = math.floor(X * 0.75 + (Z + 30) * 0.55)
			if u % 6 == 0 and X > 4 then return D end
		elseif Z < 15 then
			if math.floor(Z) % 5 == 4 and y < 8 then return D end
			return y < 8 and E or nil
		elseif y == 8 and (X < 11 and Z > 17 and Z < 27) then return (x + z) % 7 == 0 and D or nil end
		return nil
	end)
	-- кормовая решётка вокруг ниши
	k:eachPair(3, 4, 2, 8, RZ + 15, RZ + 32, function(x, y, z)
		if x ~= 4 then return nil end
		return (y % 2 == 0 or (z - RZ - 15) % 6 == 0) and SL or nil
	end)
	k:each(4, 35, 2, 8, RZ + 32, RZ + 32, function(x, y) return (y % 2 == 0 or (x - 4) % 6 == 0 or x == 35) and SL or nil end)
	k:pair(5, 6, 4, 4, RZ + 24, RZ + 24, SL) k:pair(9, 9, 4, 4, RZ + 29, RZ + 31, SL)
	-- цепи под лбом
	k:each(4, 35, 0, 0, 4, RZ - 4, function(x, _, z)
		return k:get(x, 1, z) ~= 0 and k:get(x, 1, z - 1) == 0 and x % 2 == 0 and ST or nil
	end)
	local y = 9
	-- прицел наводчика
	k:box(9, 14, y, y + 3, RZ - 8, RZ - 3, G) k:box(10, 13, y + 1, y + 2, RZ - 8, RZ - 8, GL) k:box(9, 14, y + 3, y + 3, RZ - 9, RZ - 3, D)
	k:box(14, 14, y, y + 3, RZ - 8, RZ - 8, D) k:box(9, 9, y, y + 3, RZ - 8, RZ - 8, D)
	-- панорама командира
	k:cylY(28, RZ - 1, 2.3, y, y + 2, D) k:box(26, 29, y + 3, y + 5, RZ - 3, RZ, G) k:box(27, 28, y + 4, y + 4, RZ - 3, RZ - 3, GL)
	-- люки
	k:cylY(28, RZ + 6, 3.8, y, y, D) k:cylY(28, RZ + 6, 2.7, y + 1, y + 1, G) k:box(27, 28, y + 2, y + 2, RZ + 6, RZ + 6, ST)
	k:cylY(12, RZ + 5, 3.6, y, y, D) k:cylY(12, RZ + 5, 2.4, y + 1, y + 1, G)
	for _, a in { -2, 0, 2 } do k:box(28 + a, 28 + a, y + 1, y + 1, RZ + 2, RZ + 2, GL) k:box(12 + a, 12 + a, y + 1, y + 1, RZ + 1, RZ + 1, GL) end
	-- пулемёт на дистанционном станке
	k:box(31, 32, y, y + 3, RZ + 1, RZ + 3, D)
	-- дымовые гранаты: три пары труб на борт
	k:eachPair(1, 3, 4, 8, RZ - 2, RZ + 6, function(x, yy, z)
		if yy == 6 or (z - RZ + 2) % 4 == 3 then return nil end
		if z <= RZ - 1 or (z - RZ + 2) % 4 == 0 then return x == 3 and T2 or BLK end
		return x >= 2 and T2 or nil
	end)
	-- ящики, антенны, датчик ветра
	k:box(10, 17, y, y + 1, RZ + 18, RZ + 24, G) k:box(22, 29, y, y + 1, RZ + 18, RZ + 24, E) k:box(12, 12, y + 1, y + 1, RZ + 18, RZ + 18, ST) k:box(15, 15, y + 1, y + 1, RZ + 18, RZ + 18, ST)
	k:pair(8, 8, y, y + 7, RZ + 27, RZ + 27, BLK) k:pair(8, 8, y, y + 1, RZ + 27, RZ + 27, ST)
	k:box(20, 20, y, y + 4, RZ + 14, RZ + 14, ST) k:box(19, 21, y + 5, y + 5, RZ + 14, RZ + 14, D)
	return k
end

-- сам пулемёт: отдельная часть, крутится на станке
local function roof(): Kit.Kit
	local k = Kit.new(6, 4, 22)
	k:box(0, 3, 1, 2, 15, 21, E2) k:box(1, 1, 2, 2, 2, 14, ST) k:box(1, 1, 2, 2, 0, 1, BLK) k:box(1, 1, 1, 1, 8, 14, T2)
	k:box(4, 5, 0, 2, 16, 20, G) k:box(0, 0, 2, 3, 15, 17, GL)
	return k
end
local function gun(): Kit.Kit
	local k = Kit.new(9, 9, 52)
	k:cylZ(4.5, 4.5, 1.6, 0, 46, G)
	for _, z in { 8, 17, 31, 38 } do k:cylZ(4.5, 4.5, 1.6, z, z, D) end
	k:cylZ(4.5, 4.5, 1.6, 0, 1, ST) k:box(4, 4, 4, 4, 0, 0, BLK)
	k:box(4, 4, 6, 6, 1, 2, ST)
	k:cylZ(4.5, 4.5, 2.5, 20, 28, G) k:cylZ(4.5, 4.5, 2.5, 20, 20, D) k:cylZ(4.5, 4.5, 2.5, 28, 28, D)
	k:box(2, 6, 2, 6, 40, 42, RB)
	k:box(1, 7, 1, 7, 43, 51, G) k:box(1, 1, 7, 7, 43, 44, 0) k:box(7, 7, 7, 7, 43, 44, 0) k:box(1, 7, 1, 1, 43, 43, 0)
	return k
end

return function(): Kit.Spec
	local h, t, g = hull(), turret(), gun()
	h:camo(CAMO, 13, 3)
	t:camo(CAMO, 13, 3, 0, 14, 10)
	g:camo({ [G] = { D, S } }, 13, 3, 16, 16, -30)
	return {
		id = "t90m", cell = Kit.CELL, pal = pal,
		parts = {
			{ name = "hull", b = h:done(), at = Vector3.new(-20, 0, -40), pivot = Vector3.zero },
			{ name = "turret", b = t:done(), at = Vector3.new(-20, 14, -4 - RZ), pivot = Vector3.new(0, 14, -4), parent = "hull" },
			{ name = "gun", b = g:done(), at = Vector3.new(-4.5, 14, -4 - 14 - 49), pivot = Vector3.new(0, 18.5, -4 - 13), parent = "turret" },
			{ name = "mg", b = roof():done(), at = Vector3.new(10, 26, -20), pivot = Vector3.new(11.5, 28.5, -2), parent = "turret" },
		},
	}
end
