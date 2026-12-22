--!strict
-- Джип М1151: броневой внедорожник 4,9 на 2,3 метра. На крыше пулемёт 12,7 за щитом или противотанковая установка.
local Kit = require(script.Parent.Parent.Kit)
local C = Color3.fromRGB
local I = Kit.I
local G, D, S, T2, W, RB, ST, ST2, GL, E, GR, LAMP, SL, RED, BLK, YEL = I.G, I.D, I.S, I.T2, I.W, I.RB, I.ST, I.ST2, I.GL, I.E, I.GR, I.LAMP, I.SL, I.RED, I.BLK, I.YEL

local pal = Kit.pal(C(190, 166, 122), C(150, 126, 88), C(208, 188, 146), { [I.GR] = { c = C(50, 46, 40) } })
local F, B, R = 10.5, 41.5, 4.8

local function hull(): Kit.Kit
	local k = Kit.new(24, 26, 53)
	-- рама и низ
	k:box(6, 17, 4, 6, 3, 49, ST2)
	-- капот: чуть поднимается к стеклу
	k:each(1, 22, 6, 13, 2, 18, function(x, y, z)
		local X = math.abs(x + 0.5 - 12)
		local top = 11.4 + (z - 2) * 0.11
		if y > top or X > 11 - (y >= 11 and 0.8 or 0) then return nil end
		if y < 7 and X > 8 then return nil end
		return G
	end)
	-- кабина
	k:each(0, 23, 6, 20, 18, 51, function(x, y, z)
		local X, Z = math.abs(x + 0.5 - 12), z + 0.5
		local w = y <= 13 and 12 or 11.4 - (y - 13) * 0.32
		if X > w then return nil end
		local f = y <= 13 and 18 or 18 + (y - 13) * 0.45 -- стекло почти стоит
		local r = y <= 13 and 51 or 51 - (y - 13) * 2 -- покатая корма
		if Z < f or Z > r or y > 19 then return nil end
		return G
	end)
	-- ниши и колёса
	for _, c in { F, B } do
		k:eachPair(0, 5, 0, 11, math.floor(c - 7), math.ceil(c + 7), function(_, y, z)
			return (y + 0.5 - R) ^ 2 + (z + 0.5 - c) ^ 2 < 40 and 0 or nil
		end)
		k:wheel(0, 3, R, c, R) k:pair(4, 7, 4, 5, math.floor(c) - 1, math.floor(c), ST2)
		k:eachPair(0, 1, 9, 11, math.floor(c - 7), math.ceil(c + 7), function(x, y, z, o)
			local d = (y + 0.5 - R) ^ 2 + (z + 0.5 - c) ^ 2
			return d >= 40 and d < 56 and (o ~= 0 or x == 1) and D or nil
		end)
	end
	-- решётка, фары, бампер, лебёдка
	k:box(6, 17, 7, 11, 2, 2, D)
	for x = 7, 16, 2 do k:box(x, x, 8, 10, 2, 2, GR) end
	k:pair(3, 4, 8, 9, 1, 2, LAMP) k:pair(2, 5, 10, 10, 1, 2, D) k:pair(2, 5, 7, 7, 1, 2, D) k:pair(1, 1, 8, 9, 2, 2, I.OR)
	k:box(2, 21, 4, 6, 0, 1, ST2) k:box(9, 14, 5, 6, 0, 0, ST) k:pair(6, 6, 3, 4, 0, 1, ST)
	-- капот: решётка и стыки
	k:grille(8, 15, 12, 6, 10, GR, SL) k:box(11, 12, 12, 13, 12, 17, D) k:pair(4, 4, 12, 12, 6, 16, D)
	-- лобовое стекло из двух частей
	k:each(1, 22, 14, 18, 17, 21, function(x, y, z, o)
		if o == 0 or k:get(x, y, z - 1) ~= 0 then return nil end
		if x == 11 or x == 12 or x <= 2 or x >= 21 or y == 18 then return D end
		return GL
	end)
	-- двери: четыре, с толстыми стёклами
	k:eachPair(0, 4, 7, 18, 18, 40, function(x, y, z, o)
		if o == 0 or k:get(x - 1, y, z) ~= 0 then return nil end
		local d = z - 19
		if d == 0 or d == 9 or d == 10 or d == 19 or (y == 7 and d > 0 and d < 19) then return D end
		if y >= 14 and y <= 17 and ((d >= 2 and d <= 7) or (d >= 12 and d <= 17)) then return GL end
		if y == 12 and (d == 7 or d == 17) then return ST end
		return nil
	end)
	k:pair(0, 0, 5, 5, 19, 37, ST2) -- подножка
	-- зеркала, воздухозаборник, антенны
	k:pair(0, 0, 14, 16, 17, 17, BLK)
	k:box(21, 22, 13, 21, 14, 15, D) k:box(20, 23, 22, 23, 13, 16, D) k:box(21, 22, 22, 22, 13, 13, GR)
	k:pair(2, 2, 14, 25, 49, 49, BLK) k:pair(2, 2, 14, 14, 49, 49, ST)
	-- корма: крышка, фонари, запаска, канистра
	k:each(2, 21, 7, 13, 51, 51, function(x, y) return k:get(x, y, 50) ~= 0 and ((x == 2 or x == 21 or y == 13) and D or G) or nil end)
	k:pair(1, 2, 9, 10, 51, 51, RED) k:box(3, 20, 5, 6, 51, 52, ST2)
	k:each(8, 19, 7, 17, 51, 52, function(x, y, z)
		local d = math.sqrt((x + 0.5 - 14) ^ 2 + (y + 0.5 - 12) ^ 2)
		if d > 4.7 then return nil end
		return d > 2.7 and RB or d < 1 and ST or z == 52 and W or D
	end)
	k:box(4, 6, 7, 12, 52, 52, D) k:box(5, 5, 9, 11, 52, 52, S)
	k:cylY(12, 29, 7.4, 20, 20, D)
	return k
end

-- круглый щит стрелка с окнами
local function ring(): Kit.Kit
	local k = Kit.new(20, 12, 24)
	k:each(0, 19, 0, 7, 0, 23, function(x, y, z)
		local X, Z = math.abs(x + 0.5 - 10), z + 0.5 - 12
		local d = math.max(X, math.abs(Z), (X + math.abs(Z)) * 0.72)
		if y == 0 then return d < 7.6 and d > 4.5 and D or nil end
		if d > 8.4 or d < 7.2 then return nil end
		if Z < -5 and X < 3.5 then return nil end -- проём для ствола
		if Z > 4 and y > 4 then return nil end
		if y == 7 or y == 1 then return D end
		if y >= 4 and y <= 5 and (X < 2 or math.abs(Z) < 3 or math.abs(X - 5.5) < 1.2) then return GL end
		return G
	end)
	return k
end
return function(kind: string): Kit.Spec
	local tow = kind == "tow"
	local g
	if tow then
		g = Kit.new(11, 13, 30)
		g:cylZ(4.5, 7.5, 2.6, 0, 27, D) g:cylZ(4.5, 7.5, 1.6, 0, 0, BLK) g:cylZ(4.5, 7.5, 3.1, 2, 3, G) g:cylZ(4.5, 7.5, 3.1, 23, 25, G) g:cylZ(4.5, 7.5, 1.6, 27, 27, BLK)
		g:box(8, 10, 5, 10, 10, 18, G) g:box(8, 10, 8, 9, 10, 10, GL) g:box(8, 8, 6, 6, 10, 10, RED) g:box(3, 5, 0, 4, 13, 16, ST2) g:box(4, 4, 10, 10, 2, 20, ST2)
	else
		g = Kit.new(9, 10, 32)
		g:cylZ(3.5, 6.5, 1.1, 0, 17, ST2) g:box(3, 3, 6, 6, 0, 0, BLK) g:cylZ(3.5, 6.5, 1.6, 6, 15, ST2)
		for z = 7, 14, 2 do g:box(3, 3, 8, 8, z, z, BLK) end
		g:box(2, 4, 5, 7, 16, 25, ST2) g:box(3, 3, 8, 8, 16, 23, ST) g:pair(3, 3, 6, 6, 26, 28, D) g:box(5, 7, 3, 6, 17, 21, I.G) g:box(5, 5, 7, 7, 17, 20, YEL) g:box(2, 4, 0, 4, 18, 20, D)
	end
	return { id = tow and "m1151t" or "m1151", cell = Kit.CELL, pal = pal, parts = {
		{ name = "hull", b = hull():done(), at = Vector3.new(-12, 0, -26), pivot = Vector3.zero },
		{ name = "turret", b = ring():done(), at = Vector3.new(-10, 21, 3 - 12), pivot = Vector3.new(0, 21, 3), parent = "hull" },
		{ name = "gun", b = g:done(), at = tow and Vector3.new(-4.5, 22, 3 - 18) or Vector3.new(-3.5, 20.5, 3 - 24), pivot = Vector3.new(0, tow and 28 or 26, 3), parent = "turret" },
	} }
end
