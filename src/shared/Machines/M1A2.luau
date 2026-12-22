--!strict
-- М1А2 Абрамс. Корпус 7,9 на 3,7 метра, пушка 120 мм, плоская угловатая башня, песочный цвет.
local Kit = require(script.Parent.Parent.Kit)
local C = Color3.fromRGB
local I = Kit.I
local G, D, S, T2, W, RB, ST, ST2, GL, E, GR, LAMP, SL, RED, BLK, YEL = I.G, I.D, I.S, I.T2, I.W, I.RB, I.ST, I.ST2, I.GL, I.E, I.GR, I.LAMP, I.SL, I.RED, I.BLK, I.YEL

local function wide(plan: { { number } }, z: number): number
	if z < plan[1][1] or z > plan[#plan][1] then return -1 end
	for i = 2, #plan do
		local a, b = plan[i - 1], plan[i]
		if z <= b[1] then return a[2] + (b[2] - a[2]) * (z - a[1]) / (b[1] - a[1]) end
	end
	return -1
end

local pal = Kit.pal(C(196, 172, 128), C(158, 134, 96), C(214, 194, 152), { [I.GR] = { c = C(54, 48, 40) }, [I.SL] = { c = C(142, 122, 90) } })
local WH = {} for i = 0, 6 do WH[i + 1] = 17 + i * 7.7 end

local function hull(): Kit.Kit
	local k = Kit.new(38, 18, 82)
	k:tracks({ x0 = 1, x1 = 6, f = { 10, 6.6, 3.8 }, b = { 72, 6.4, 4.3 }, z0 = 15, z1 = 65, wheels = WH, wr = 3.6, wy = 4.5 })
	k:each(7, 30, 3, 13, 4, 77, function(_, y, z)
		local f = y <= 9 and 4 + (9 - y) * 1.4 or ({ 5, 10, 18, 28 })[y - 9]
		local r = y >= 6 and 77 or 77 - (6 - y) * 1.3
		if z < f or z > r then return nil end
		return y <= 5 and D or G
	end)
	k:eachPair(1, 6, 11, 13, 7, 77, function(_, y, z) return z >= ({ 7, 17, 27 })[y - 10] and G or nil end)
	-- борта: семь тяжёлых щитов
	k:eachPair(0, 0, 5, 12, 7, 77, function(_, y, z)
		if y == 12 and z < 16 then return nil end
		if z > 67 and y < 8 then return nil end
		if (z - 7) % 10 == 9 then return D end
		return y == 5 and RB or E
	end)
	for z = 11, 71, 10 do k:pair(0, 0, 11, 11, z, z, ST2) k:pair(0, 0, 11, 11, z + 2, z + 2, ST2) end
	k:pair(1, 6, 7, 10, 5, 6, RB) k:pair(1, 6, 7, 10, 78, 78, RB)
	-- нос: крюки, фары в рамке
	k:pair(9, 10, 6, 7, 2, 4, ST) k:pair(3, 7, 12, 13, 12, 14, G) k:pair(4, 6, 12, 13, 12, 12, LAMP) k:pair(3, 3, 12, 14, 11, 12, ST2) k:pair(7, 7, 12, 14, 11, 12, ST2) k:pair(3, 7, 14, 14, 11, 12, ST2)
	k:each(9, 28, 10, 12, 5, 26, function(x, y, z, o) return o == G and k:get(x, y + 1, z) == 0 and (x == 13 or x == 24) and D or nil end)
	-- люк механика по центру
	k:box(15, 22, 14, 14, 25, 30, D) k:box(16, 21, 14, 14, 26, 29, G) k:box(17, 20, 13, 14, 24, 24, GL)
	-- крыша моторного отсека
	k:grille(9, 17, 13, 60, 67, GR, SL) k:grille(20, 28, 13, 60, 67, GR, SL) k:grille(9, 17, 13, 70, 75, GR, SL) k:grille(20, 28, 13, 70, 75, GR, SL)
	k:pair(2, 5, 14, 14, 62, 65, D) k:pair(2, 5, 13, 13, 50, 58, D) k:pair(3, 4, 13, 13, 51, 57, E)
	-- корма: решётка выхлопа во всю ширину
	k:each(8, 29, 6, 12, 77, 77, function(x, y) return (y == 12 or y == 6 or x == 8 or x == 29 or x == 18 or x == 19) and G or y % 2 == 0 and SL or GR end)
	k:pair(2, 4, 11, 12, 78, 78, D) k:pair(2, 2, 11, 11, 79, 79, RED) k:pair(10, 11, 4, 5, 77, 79, ST)
	return k
end

local PLAN = { { -22, 5 }, { -20, 8 }, { -11, 16.2 }, { -5, 17.4 }, { 11, 17.4 }, { 15, 16 }, { 29, 15 } }
local RZ = 28
local function turret(): Kit.Kit
	local k = Kit.new(38, 20, 66)
	k:cylY(19, RZ, 12, 0, 0, GR)
	k:each(0, 37, 1, 9, 0, 60, function(x, y, z)
		local X, Z = math.abs(x + 0.5 - 19), z + 0.5 - RZ
		local lid = Z > -7 and 9 or 9 - math.floor((-7 - Z) / 7)
		if y > lid then return nil end
		if Z > 13 and y < 2 then return nil end
		if X > wide(PLAN, Z) - (y == 1 and 0.8 or 0) - (y == lid and 0.8 or 0) then return nil end
		return G
	end)
	-- швы брони
	k:each(0, 37, 1, 9, 0, 60, function(x, y, z, o)
		if o == 0 or not k:open(x, y, z) then return nil end
		local X, Z = math.floor(math.abs(x + 0.5 - 19)), z - RZ
		if (Z == -5 or Z == 12) and X > 5 then return D end
		if y >= 9 and X == 11 and Z > 13 then return D end
		if y >= 9 and Z == 20 and X < 11 then return D end
		return nil
	end)
	-- ящики по бокам и дымовые трубы
	k:eachPair(0, 1, 3, 7, RZ + 2, RZ + 27, function(_, _, z) return (z - RZ - 2) % 9 == 8 and D or E end)
	k:eachPair(0, 1, 4, 7, RZ - 3, RZ, function(x, y, z) return z == RZ - 3 and BLK or (y == 5 or y == 7) and T2 or ST2 end)
	for z = RZ + 5, RZ + 23, 9 do k:pair(0, 0, 6, 6, z, z, ST2) k:pair(0, 0, 6, 6, z + 2, z + 2, ST2) end
	-- корзина на корме
	k:each(4, 33, 2, 9, RZ + 30, RZ + 35, function(x, y, z)
		local side = x == 4 or x == 33 or z == RZ + 35
		if y == 2 then return (x + z) % 2 == 0 and SL or nil end
		return side and (y % 3 == 0 or (x + z) % 6 == 0) and SL or nil
	end)
	k:box(7, 15, 3, 6, RZ + 30, RZ + 33, I.LB) k:box(18, 29, 3, 5, RZ + 30, RZ + 33, D) k:box(20, 22, 6, 6, RZ + 30, RZ + 33, ST2)
	-- прицел наводчика, тепловизор командира
	k:box(24, 30, 10, 12, RZ - 9, RZ - 2, G) k:box(25, 26, 11, 11, RZ - 9, RZ - 9, GL) k:box(28, 29, 11, 11, RZ - 9, RZ - 9, GL) k:box(24, 30, 13, 13, RZ - 9, RZ - 4, D)
	k:cylY(12, RZ - 6, 2.6, 10, 11, D) k:cylY(12, RZ - 6, 2.2, 12, 14, G) k:box(11, 12, 13, 13, RZ - 9, RZ - 8, GL)
	-- люк командира и пулемёт 12,7
	k:cylY(27, RZ + 6, 4.3, 10, 10, D) k:cylY(27, RZ + 6, 3, 11, 11, G)
	for a = 0, 5 do local q = a * math.pi / 3 local x, z = math.floor(27 + 4 * math.cos(q)), math.floor(RZ + 6 + 4 * math.sin(q)) k:box(x, x, 11, 11, z, z, GL) end
	k:box(25, 29, 11, 12, RZ, RZ + 1, D)
	-- люк заряжающего и пулемёт за щитом
	k:cylY(12, RZ + 7, 3.8, 10, 10, D) k:cylY(12, RZ + 7, 2.5, 11, 11, G) k:mg(12, 14, RZ - 1, 8) k:box(8, 10, 12, 16, RZ + 1, RZ + 1, E) k:box(14, 16, 12, 16, RZ + 1, RZ + 1, E)
	-- антенны, датчик ветра
	k:pair(6, 6, 10, 18, RZ + 27, RZ + 27, BLK) k:pair(6, 6, 10, 10, RZ + 27, RZ + 27, ST) k:box(19, 19, 10, 13, RZ + 24, RZ + 24, ST2) k:box(18, 20, 14, 14, RZ + 24, RZ + 24, ST2)
	return k
end
-- пулемёт командира: отдельная часть, крутится на станке
local function roof(): Kit.Kit
	local k = Kit.new(7, 5, 19)
	k:mg(3, 3, 13, 13) k:box(0, 1, 1, 3, 14, 17, G) k:box(0, 0, 2, 2, 13, 13, GL)
	return k
end
local function gun(): Kit.Kit
	local k = Kit.new(11, 9, 54)
	k:cylZ(5.5, 4.5, 1.6, 0, 46, G)
	for _, z in { 2, 13, 30, 36 } do k:cylZ(5.5, 4.5, 1.6, z, z, D) end
	k:box(5, 5, 4, 4, 0, 0, BLK) k:box(5, 5, 6, 6, 1, 3, ST2)
	k:cylZ(5.5, 4.5, 2.5, 19, 27, G) k:cylZ(5.5, 4.5, 2.5, 19, 19, D) k:cylZ(5.5, 4.5, 2.5, 27, 27, D)
	k:box(3, 7, 2, 6, 41, 43, D) k:box(1, 9, 1, 7, 44, 53, G) k:box(1, 9, 7, 7, 44, 45, 0) k:box(1, 9, 1, 1, 44, 45, 0) k:box(8, 8, 5, 5, 42, 43, BLK)
	return k
end
return function(): Kit.Spec
	return { id = "m1a2", cell = Kit.CELL, pal = pal, parts = {
		{ name = "hull", b = hull():done(), at = Vector3.new(-19, 0, -41), pivot = Vector3.zero },
		{ name = "turret", b = turret():done(), at = Vector3.new(-19, 14, 1 - RZ), pivot = Vector3.new(0, 14, 1), parent = "hull" },
		{ name = "gun", b = gun():done(), at = Vector3.new(-5.5, 14.5, 1 - 20 - 48), pivot = Vector3.new(0, 19, 1 - 15), parent = "turret" },
		{ name = "mg", b = roof():done(), at = Vector3.new(5, 26, -15), pivot = Vector3.new(8.5, 29.5, 0), parent = "turret" },
	} }
end
