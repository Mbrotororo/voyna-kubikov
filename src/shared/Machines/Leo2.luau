--!strict
-- Леопард 2А7. Корпус 7,7 на 3,7 метра, длинная пушка 120 мм, клиновидная башня, трёхцветный камуфляж.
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

local pal = Kit.pal(C(84, 100, 68), C(48, 50, 46), C(116, 88, 62))
local WH = {} for i = 0, 6 do WH[i + 1] = 16.5 + i * 7.7 end

local function hull(): Kit.Kit
	local k = Kit.new(38, 18, 80)
	k:tracks({ x0 = 1, x1 = 6, f = { 9.5, 6.8, 3.6 }, b = { 70.5, 6.5, 4.2 }, z0 = 14, z1 = 63, wheels = WH, wr = 3.7, wy = 4.6 })
	k:each(7, 30, 3, 13, 4, 76, function(_, y, z)
		local f = y <= 8 and 4 + (8 - y) * 1.3 or ({ 5, 8, 12, 17, 23 })[y - 8]
		local r = y >= 7 and 76 or 76 - (7 - y) * 1.2
		if z < f or z > r then return nil end
		return y <= 5 and D or G
	end)
	k:eachPair(1, 6, 11, 13, 7, 76, function(_, y, z) return z >= ({ 8, 15, 23 })[y - 10] and G or nil end)
	-- борта: впереди толстые щиты, сзади резина
	k:eachPair(0, 1, 5, 12, 7, 38, function(x, y, z)
		if (z - 7) % 8 == 7 then return x == 1 and D or nil end
		if y == 12 and z < 14 then return nil end
		return x == 0 and (y == 12 or y == 5) and nil or E
	end)
	k:eachPair(1, 1, 5, 12, 39, 74, function(_, y, z)
		if z > 66 and y < 8 then return nil end
		if y == 5 and (z // 3) % 2 == 0 then return nil end
		return y <= 7 and RB or (z - 39) % 9 == 8 and D or G
	end)
	k:pair(2, 6, 7, 10, 5, 6, RB) k:pair(1, 6, 7, 11, 77, 77, RB)
	-- нос
	k:pair(9, 10, 5, 6, 2, 4, ST) k:pair(3, 5, 12, 13, 11, 12, D) k:pair(3, 5, 12, 13, 11, 11, LAMP) k:pair(2, 2, 12, 14, 10, 11, ST2) k:pair(6, 6, 12, 14, 10, 11, ST2)
	for _, x in { 12, 16, 20, 24 } do k:each(x, x + 1, 9, 12, 5, 22, function(xx, y, z, o) return o == G and k:get(xx, y + 1, z) == 0 and z % 4 < 2 and D or nil end) end
	k:box(21, 27, 14, 14, 23, 28, D) k:box(22, 26, 14, 14, 24, 27, G) k:box(23, 25, 14, 14, 22, 22, GL)
	-- корма: два круглых вентилятора, решётки
	for _, x in { 12.5, 25.5 } do k:cylY(x, 67, 5.6, 14, 14, G) k:cylY(x, 67, 4.6, 14, 14, GR) k:cylY(x, 67, 1.4, 14, 14, ST2) k:box(math.floor(x), math.floor(x), 14, 14, 63, 71, SL) k:box(math.floor(x) - 4, math.floor(x) + 4, 14, 14, 67, 67, SL) end
	k:grille(9, 28, 13, 56, 59, GR, SL)
	k:each(9, 28, 7, 12, 76, 76, function(x, y) return (x == 18 or x == 19) and G or (y == 12 or y == 7) and G or x % 2 == 0 and SL or GR end)
	k:pair(3, 4, 12, 12, 78, 78, RED) k:pair(2, 5, 11, 12, 77, 77, D) k:pair(10, 11, 4, 5, 76, 78, ST)
	k:pair(2, 5, 14, 14, 40, 60, E) k:pair(2, 5, 14, 14, 50, 50, D)
	return k
end

local PLAN = { { -28, 3.5 }, { -25, 7 }, { -12, 16 }, { -7, 17.2 }, { 12, 17 }, { 15, 16 }, { 30, 15.4 } }
local RZ = 30
local function turret(): Kit.Kit
	local k = Kit.new(38, 20, 68)
	k:cylY(19, RZ, 12, 0, 0, GR)
	k:each(0, 37, 1, 9, 0, 62, function(x, y, z)
		local X, Z = math.abs(x + 0.5 - 19), z + 0.5 - RZ
		if Z > 14 and y < 2 then return nil end
		local back = Z < -4 and (y <= 2 and 4 or y >= 8 and 6 or y >= 6 and 3 or 0) or 0 -- клин: острый край посередине высоты
		if X > wide(PLAN, Z - back) - (y == 9 and 0.8 or 0) then return nil end
		if Z < -9 then return E end
		return G
	end)
	k:each(0, 37, 1, 9, 0, 62, function(x, y, z, o)
		if o == 0 or not k:open(x, y, z) then return nil end
		local X, Z = math.floor(math.abs(x + 0.5 - 19)), z - RZ
		if Z == -9 and X > 5 then return D end
		if (Z == 4 or Z == 15) and X > 13 and y > 1 then return D end
		if y == 9 and X == 9 and Z > 14 and Z < 28 then return D end
		return nil
	end)
	-- щель под прицел в правом клине
	k:box(24, 29, 8, 9, RZ - 14, RZ - 6, 0) k:box(24, 29, 8, 10, RZ - 7, RZ - 3, G) k:box(25, 28, 8, 9, RZ - 8, RZ - 8, GL) k:box(24, 29, 11, 11, RZ - 8, RZ - 3, D)
	-- панорамный прицел
	k:cylY(24, RZ + 1, 2.3, 10, 11, D) k:box(22, 25, 12, 14, RZ - 1, RZ + 2, G) k:box(23, 24, 13, 13, RZ - 1, RZ - 1, GL)
	-- люки
	k:cylY(27, RZ + 8, 4.1, 10, 10, D) k:cylY(27, RZ + 8, 2.8, 11, 11, G) k:cylY(11, RZ + 7, 3.9, 10, 10, D) k:cylY(11, RZ + 7, 2.6, 11, 11, G)
	for a = 0, 5 do local q = a * math.pi / 3 local x, z = math.floor(27 + 3.8 * math.cos(q)), math.floor(RZ + 8 + 3.8 * math.sin(q)) k:box(x, x, 11, 11, z, z, GL) end
	-- дистанционный пулемёт
	k:box(10, 13, 10, 11, RZ - 2, RZ + 1, D)
	-- дымовые трубы у кормы
	k:eachPair(0, 1, 4, 8, RZ + 16, RZ + 27, function(x, y, z)
		if y == 6 or (z - RZ - 16) % 3 == 2 then return nil end
		return x == 0 and BLK or T2
	end)
	-- ящики на корме
	k:box(5, 32, 3, 8, RZ + 31, RZ + 35, G) k:box(12, 12, 3, 8, RZ + 31, RZ + 35, D) k:box(25, 25, 3, 8, RZ + 31, RZ + 35, D) k:box(5, 32, 9, 9, RZ + 32, RZ + 34, SL)
	for x = 8, 29, 7 do k:box(x, x, 6, 6, RZ + 36, RZ + 36, ST2) end
	k:pair(7, 7, 10, 18, RZ + 28, RZ + 28, BLK) k:pair(7, 7, 10, 10, RZ + 28, RZ + 28, ST) k:box(19, 19, 10, 13, RZ + 22, RZ + 22, ST2) k:box(18, 20, 14, 14, RZ + 22, RZ + 22, ST2)
	return k
end
-- пулемёт на крыше: отдельная часть, крутится на станке
local function roof(): Kit.Kit
	local k = Kit.new(7, 5, 18)
	k:mg(3, 3, 12, 12) k:box(0, 1, 1, 3, 13, 16, G) k:box(0, 0, 2, 2, 12, 12, GL)
	return k
end
local function gun(): Kit.Kit
	local k = Kit.new(9, 9, 68)
	k:cylZ(4.5, 4.5, 1.6, 0, 60, G)
	for _, z in { 2, 12, 22, 42, 50 } do k:cylZ(4.5, 4.5, 1.6, z, z, D) end
	k:box(4, 4, 4, 4, 0, 0, BLK) k:box(4, 4, 6, 6, 1, 3, ST2)
	k:cylZ(4.5, 4.5, 2.5, 30, 38, G) k:cylZ(4.5, 4.5, 2.5, 30, 30, D) k:cylZ(4.5, 4.5, 2.5, 38, 38, D)
	k:box(2, 6, 2, 6, 54, 56, D) k:box(1, 7, 1, 7, 57, 67, G) k:box(1, 7, 7, 7, 57, 58, 0) k:box(7, 7, 5, 5, 56, 57, BLK)
	return k
end
return function(): Kit.Spec
	local h, t, g = hull(), turret(), gun()
	h:camo(Kit.CAMO, 15, 21) t:camo(Kit.CAMO, 15, 21, 0, 14, 10) g:camo(Kit.CAMO, 15, 21, 15, 15, -40)
	return { id = "leo2", cell = Kit.CELL, pal = pal, parts = {
		{ name = "hull", b = h:done(), at = Vector3.new(-19, 0, -40), pivot = Vector3.zero },
		{ name = "turret", b = t:done(), at = Vector3.new(-19, 14, 1 - RZ), pivot = Vector3.new(0, 14, 1), parent = "hull" },
		{ name = "gun", b = g:done(), at = Vector3.new(-4.5, 14.5, 1 - 24 - 60), pivot = Vector3.new(0, 19, 1 - 18), parent = "turret" },
		{ name = "mg", b = roof():done(), at = Vector3.new(-11, 25, -15), pivot = Vector3.new(-7.5, 28.5, -1), parent = "turret" },
	} }
end
