--!strict
-- БТР-80 и БТР-82А. Восемь колёс, корпус лодкой 7,7 на 2,9 метра. Отличаются башней: пулемёт 14,5 или пушка 30 мм.
local Kit = require(script.Parent.Parent.Kit)
local C = Color3.fromRGB
local I = Kit.I
local G, D, S, T2, W, RB, ST, ST2, GL, E, GR, LAMP, SL, RED, BLK, YEL = I.G, I.D, I.S, I.T2, I.W, I.RB, I.ST, I.ST2, I.GL, I.E, I.GR, I.LAMP, I.SL, I.RED, I.BLK, I.YEL

local pal = Kit.pal(C(96, 110, 70), C(58, 68, 46), C(148, 130, 92))
local WH = { 14.5, 30.5, 48.5, 63.5 }
local R = 5.6

local function hull(): Kit.Kit
	local k = Kit.new(30, 24, 80)
	k:each(0, 29, 5, 19, 2, 77, function(x, y, z)
		local X, Z = math.abs(x + 0.5 - 15), z + 0.5
		local w = y >= 13 and 14 - (y - 13) * 0.62 or y >= 7 and 14 or 11
		local f = y <= 12 and 3 + (12 - y) * 1.5 or 3 + (y - 12) * 2.1
		local r = y < 9 and 76 - (9 - y) * 1.6 or y > 13 and 76 - (y - 13) * 0.8 or 76
		if Z < f or Z > r then return nil end
		w -= math.max(0, 9 - (Z - f)) * 0.32 -- нос сужается
		if X > w then return nil end
		return y <= 6 and D or G
	end)
	-- колёсные ниши
	for _, c in WH do
		k:eachPair(0, 4, 0, 13, math.floor(c - 8), math.ceil(c + 8), function(_, y, z)
			local d = math.sqrt((y + 0.5 - R) ^ 2 + (z + 0.5 - c) ^ 2)
			return d < 7 and 0 or nil
		end)
		k:eachPair(5, 5, 2, 11, math.floor(c - 6), math.ceil(c + 6), function(_, y, z, o) return o ~= 0 and (y + 0.5 - R) ^ 2 + (z + 0.5 - c) ^ 2 < 49 and GR or nil end)
		k:wheel(0, 3, R, c, R) k:pair(4, 6, 5, 6, math.floor(c) - 1, math.floor(c), ST2)
	end
	-- кромка борта и волноотражатель на носу
	k:each(0, 29, 13, 13, 6, 74, function(x, _, z, o) return o ~= 0 and k:open(x, 13, z) and D or nil end)
	k:each(4, 25, 13, 14, 4, 9, function(x, y, z, o) return o ~= 0 and k:get(x, y + 1, z) == 0 and E or nil end)
	k:box(5, 24, 14, 14, 9, 9, D)
	-- лобовые окна с откинутыми крышками
	k:pair(5, 11, 16, 18, 10, 17, 0)
	k:each(5, 24, 15, 18, 10, 19, function(x, y, z, o)
		if x >= 12 and x <= 17 then return nil end
		if o == 0 and z == 14 + (y - 16) * 2 - 1 and y >= 16 then return GL end
		return nil
	end)
	k:pair(5, 11, 16, 18, 14, 18, GL) k:pair(5, 11, 16, 18, 15, 20, G) k:pair(4, 4, 16, 18, 13, 17, D) k:pair(12, 12, 16, 18, 13, 17, D) k:pair(8, 8, 16, 18, 13, 14, D)
	k:pair(5, 11, 19, 20, 17, 20, D) k:pair(6, 10, 20, 20, 16, 19, E)
	-- фары на носу
	k:pair(3, 5, 14, 15, 8, 10, D) k:pair(3, 5, 14, 15, 8, 8, LAMP) k:pair(2, 2, 14, 16, 7, 9, ST2) k:pair(6, 6, 14, 16, 7, 9, ST2)
	k:pair(9, 10, 6, 7, 7, 10, ST)
	-- боковая дверь между второй и третьей осью
	k:eachPair(0, 6, 7, 17, 36, 43, function(x, y, z, o)
		if o == 0 or not k:open(x, y, z) then return nil end
		if z == 36 or z == 43 or y == 7 or y == 17 or y == 12 then return D end
		return E
	end)
	k:pair(0, 0, 10, 10, 41, 41, ST) k:pair(0, 0, 4, 4, 37, 42, ST2) k:pair(1, 4, 4, 5, 37, 42, ST2)
	-- бойницы
	for _, z in { 26, 47, 54 } do
		k:eachPair(0, 5, 15, 15, z, z + 1, function(x, y, zz, o) return o ~= 0 and k:get(x - 1, y, zz) == 0 and ST2 or nil end)
	end
	-- крыша: люки, решётки двигателя
	k:pair(6, 12, 20, 20, 42, 49, D) k:pair(7, 11, 20, 20, 43, 48, E) k:pair(9, 9, 21, 21, 47, 47, ST)
	k:grille(7, 13, 19, 60, 70, GR, SL) k:grille(16, 22, 19, 60, 70, GR, SL)
	-- глушители по бокам кормы
	k:eachPair(1, 4, 15, 18, 60, 71, function(x, y, z) return (x == 1 and (y == 15 or y == 18)) and 0 or (z % 4 == 0 and T2 or ST2) end)
	k:pair(1, 3, 16, 17, 72, 73, BLK)
	-- корма: водомёт, лестница, фонари
	k:each(9, 20, 6, 13, 74, 77, function(x, y, z, o)
		local d = math.sqrt((x + 0.5 - 15) ^ 2 + (y + 0.5 - 9.5) ^ 2)
		if d > 4.2 then return nil end
		return z >= 76 and (d > 3.1 and D or SL) or o
	end)
	k:pair(3, 4, 13, 13, 76, 76, RED) k:pair(5, 6, 7, 7, 75, 77, ST)
	k:box(4, 4, 20, 27, 58, 58, BLK)
	k:box(23, 25, 19, 20, 26, 40, E) k:box(23, 25, 19, 20, 33, 33, D) -- ящик
	return k
end

local function turret80(): (Kit.Kit, Kit.Kit)
	local k = Kit.new(18, 12, 18)
	for y = 0, 5 do k:cylY(9, 9, 8.4 - y * 0.55, y, y, G) end
	k:cylY(9, 9, 8.6, 0, 0, D)
	k:box(3, 5, 5, 8, 4, 7, G) k:box(3, 5, 7, 7, 4, 4, GL) k:box(3, 5, 9, 9, 3, 7, D)
	k:cylY(10, 11, 3, 6, 6, D) k:cylY(10, 11, 2, 7, 7, E)
	for i = 0, 2 do k:box(5 + i * 3, 6 + i * 3, 2, 5, 17, 17, i % 2 == 0 and ST2 or T2) k:box(5 + i * 3, 6 + i * 3, 5, 5, 16, 17, BLK) end
	local g = Kit.new(9, 7, 34)
	g:box(2, 6, 1, 5, 24, 33, D) g:cylZ(4.5, 3.5, 1.1, 0, 24, ST2) g:cylZ(4.5, 3.5, 1.6, 0, 2, ST2) g:box(4, 4, 3, 3, 0, 0, BLK) g:cylZ(4.5, 3.5, 1.6, 14, 23, ST2)
	g:box(6, 6, 2, 2, 14, 24, BLK)
	return k, g
end
local function turret82(): (Kit.Kit, Kit.Kit)
	local k = Kit.new(20, 14, 22)
	for y = 0, 2 do k:cylY(10, 11, 8.8 - y * 0.6, y, y, y == 0 and D or G) end
	k:pair(2, 5, 3, 8, 5, 17, G) k:pair(2, 2, 3, 8, 11, 11, D) k:pair(3, 4, 5, 6, 5, 5, D) k:box(6, 13, 3, 4, 7, 18, G)
	k:box(2, 5, 9, 11, 7, 11, D) k:box(3, 4, 10, 10, 7, 7, GL) k:cylY(15.5, 13, 2.2, 9, 9, D) k:cylY(15.5, 13, 1.3, 10, 10, E)
	k:pair(0, 1, 4, 5, 6, 9, T2) k:pair(0, 1, 7, 8, 6, 9, T2) k:pair(0, 1, 4, 5, 6, 6, BLK) k:pair(0, 1, 7, 8, 6, 6, BLK)
	k:box(6, 13, 3, 7, 18, 20, E)
	local g = Kit.new(9, 8, 46)
	g:box(2, 6, 1, 6, 30, 45, D) g:box(3, 5, 7, 7, 34, 42, G) g:cylZ(4.5, 3.5, 1.1, 0, 30, ST2) g:cylZ(4.5, 3.5, 1.6, 0, 3, ST2) g:box(4, 4, 3, 3, 0, 0, BLK)
	for _, z in { 9, 16, 23 } do g:cylZ(4.5, 3.5, 1.6, z, z + 1, T2) end
	g:box(6, 6, 2, 2, 22, 30, BLK) g:box(1, 1, 2, 5, 32, 40, YEL) g:box(1, 1, 2, 5, 32, 40, D)
	return k, g
end

return function(kind: string): Kit.Spec
	local h = hull()
	local new = kind == "82"
	local t, g
	if new then t, g = turret82() else t, g = turret80() end
	h:camo(Kit.CAMO, 13, new and 44 or 12) t:camo(Kit.CAMO, 13, new and 44 or 12, 6, 20, 20)
	local tz = -13 -- ось башни от середины машины
	return { id = new and "btr82" or "btr80", cell = Kit.CELL, pal = pal, parts = {
		{ name = "hull", b = h:done(), at = Vector3.new(-15, 0, -40), pivot = Vector3.zero },
		{ name = "turret", b = t:done(), at = new and Vector3.new(-10, 20, tz - 11) or Vector3.new(-9, 20, tz - 9), pivot = Vector3.new(0, 20, tz), parent = "hull" },
		{ name = "gun", b = g:done(), at = new and Vector3.new(-4.5, 23, tz - 36) or Vector3.new(-4.5, 20.5, tz - 32), pivot = new and Vector3.new(0, 26.5, tz + 2) or Vector3.new(0, 24, tz - 4), parent = "turret" },
	} }
end
