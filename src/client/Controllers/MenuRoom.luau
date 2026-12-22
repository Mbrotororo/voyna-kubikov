-- Ангар главного меню: бетонный пол, поворотный круг, фермы под крышей, ворота с дневным светом, верстак, ящики, стойка с оружием.
-- Стоит высоко над картой, есть только у самого игрока. Room.build() собирает один раз, Room.light(true) включает его свет.
local RS = game:GetService("ReplicatedStorage")
local L = game:GetService("Lighting")
local Room = { at = Vector3.new(3000, 3000, 3000), top = 1.1 } -- top: высота круга над полом
local V, CF, C3, rad = Vector3.new, CFrame.new, Color3.fromRGB, math.rad
local M = Enum.Material
local W, D, H = 132, 170, 46 -- ширина, глубина, высота
local home: Folder
local WALL, STEEL, DARK, YEL, INK, OLIVE = C3(148, 156, 146), C3(86, 92, 92), C3(48, 51, 53), C3(214, 158, 38), C3(28, 29, 30), C3(84, 92, 64)

local function P(size, cf, color, mat, p)
	local o = Instance.new(p and p.wedge and "WedgePart" or "Part")
	o.Anchored, o.CanCollide, o.CanQuery, o.CanTouch = true, false, false, false
	o.TopSurface, o.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	o.Size, o.CFrame, o.Color, o.Material = size, CF(Room.at) * cf, color, mat or M.SmoothPlastic
	if p then
		if p.cyl then (o :: any).Shape = Enum.PartType.Cylinder end
		if p.t then o.Transparency = p.t end
		if p.r then o.Reflectance = p.r end
		if p.noshadow then o.CastShadow = false end
	end
	o.Parent = p and p.to or home
	return o
end
local function cyl(r, h, cf, color, mat, p) p = p or {} p.cyl = true return P(V(h, r * 2, r * 2), cf * CFrame.Angles(0, 0, rad(90)), color, mat, p) end -- стоячий цилиндр
local function beam(a, b, w, color, mat, p) return P(V(w, w, (b - a).Magnitude), CFrame.lookAt((a + b) / 2, b), color, mat, p) end
local function lamp(class, part, p) local l = Instance.new(class) for k, v in p do (l :: any)[k] = v end l.Parent = part return l end

local function crate(x, z, w, h, d, a, color)
	local c = CF(x, 0, z) * CFrame.Angles(0, rad(a or 0), 0)
	P(V(w, h, d), c * CF(0, h / 2, 0), color or OLIVE, M.WoodPlanks)
	for _, s in { -1, 1 } do
		P(V(w + 0.16, 0.34, d + 0.16), c * CF(0, h / 2 + s * (h / 2 - 0.3), 0), (color or OLIVE):Lerp(INK, 0.3), M.Wood)
		P(V(0.34, h, d + 0.2), c * CF(s * (w / 2 - 0.4), h / 2, 0), STEEL, M.Metal)
	end
	P(V(0.7, 0.4, 0.14), c * CF(0, h * 0.72, -d / 2 - 0.12), DARK, M.Metal)
	return c
end
local function barrel(x, z, color, a)
	local c = CF(x, 0, z) * CFrame.Angles(0, rad(a or 0), 0)
	cyl(1.05, 3.2, c * CF(0, 1.6, 0), color, M.Metal)
	for _, y in { 0.12, 1.1, 2.1, 3.1 } do cyl(1.12, 0.14, c * CF(0, y, 0), color:Lerp(INK, 0.25), M.Metal) end
	cyl(0.2, 0.12, c * CF(0.5, 3.24, 0.2), DARK, M.Metal)
end
-- настоящее оружие из наших моделей: на стойке и на верстаке
local function gun(id, cf)
	local art = RS:FindFirstChild("GunArt")
	if not art or not art:FindFirstChild(id) then return end
	for _, p in art[id]:GetChildren() do
		if not p:IsA("BasePart") then continue end
		local c = p:Clone() c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
		c.CFrame = CF(Room.at) * cf * p.CFrame c.Parent = home
	end
end

function Room.build()
	if home then return end
	home = Instance.new("Folder") home.Name = "Ангар"
	-- пол плитами, швы, разметка
	P(V(W, 2, D), CF(0, -1, 0), C3(116, 114, 108), M.Concrete)
	for x = -3, 3 do P(V(0.18, 0.04, D), CF(x * 19, 0.01, 0), C3(70, 69, 66), M.Concrete) end
	for z = -4, 4 do P(V(W, 0.04, 0.18), CF(0, 0.012, z * 19), C3(70, 69, 66), M.Concrete) end
	for _, x in { -34, 34 } do P(V(0.7, 0.05, D - 24), CF(x, 0.02, 0), YEL, M.SmoothPlastic) end
	for _, q in { { -25, 33, 3.2 }, { 21, -36, 4.4 }, { 40, 30, 2.4 }, { -44, -22, 3.6 } } do cyl(q[3], 0.03, CF(q[1], 0.03, q[2]), C3(40, 38, 36), M.SmoothPlastic, { t = 0.45, r = 0.08 }) end
	-- поворотный круг: обод с жёлто-чёрными полосами
	cyl(25.4, 0.7, CF(0, 0.35, 0), DARK, M.Metal)
	for i = 0, 47 do
		local a = i / 48 * math.pi * 2
		P(V(3.24, 0.1, 1.5), CFrame.Angles(0, a, 0) * CF(0, 0.72, 24.4), i % 2 == 0 and YEL or INK, M.SmoothPlastic, { noshadow = true })
	end
	Room.disc = {}
	local function onDisc(p) table.insert(Room.disc, { p = p, o = CF(Room.at):Inverse() * p.CFrame }) end
	onDisc(cyl(23.4, 1.1, CF(0, 0.55, 0), C3(92, 95, 96), M.DiamondPlate))
	for i = 0, 11 do local a = i / 12 * math.pi * 2 onDisc(cyl(0.34, 0.1, CFrame.Angles(0, a, 0) * CF(0, 1.13, 21.8), STEEL, M.Metal)) end
	-- стены: бетон понизу, гофрированная сталь
	for _, s in { -1, 1 } do
		P(V(2, 9, D), CF(s * W / 2, 4.5, 0), C3(104, 104, 98), M.Concrete)
		P(V(1, H, D), CF(s * (W / 2 + 0.6), H / 2, 0), WALL, M.Metal)
		for i = 0, 41 do P(V(0.7, H - 9, 1.7), CF(s * (W / 2 - 0.1), 9 + (H - 9) / 2, -D / 2 + 2 + i * 4), i % 7 == 3 and WALL:Lerp(INK, 0.07) or WALL, M.Metal, { noshadow = true }) end
		P(V(2.3, 0.7, D), CF(s * (W / 2 - 0.1), 9.2, 0), YEL, M.SmoothPlastic)
		-- окна под крышей
		for i = 0, 6 do
			local z = -D / 2 + 18 + i * 22.4
			P(V(0.5, 7, 13), CF(s * (W / 2 - 0.5), 30, z), C3(206, 222, 232), M.Neon, { t = 0.1 })
			for k = -1, 1 do P(V(0.7, 7.4, 0.4), CF(s * (W / 2 - 0.7), 30, z + k * 4.3), DARK, M.Metal) end
			P(V(0.8, 0.5, 13.8), CF(s * (W / 2 - 0.7), 30, z), DARK, M.Metal) P(V(0.8, 0.6, 13.8), CF(s * (W / 2 - 0.7), 33.7, z), DARK, M.Metal) P(V(1.2, 0.6, 13.8), CF(s * (W / 2 - 0.8), 26.3, z), DARK, M.Metal)
		end
	end
	-- задняя стена за спиной камеры
	P(V(W, H + 16, 2), CF(0, (H + 16) / 2, D / 2 + 1), WALL, M.Metal)
	-- колонны, фермы дугой, крыша
	local function arc(x) return H - 4 + 15 * (1 - (x / (W / 2)) ^ 2) end
	for f = 0, 6 do
		local z = -D / 2 + 7 + f * 26
		for _, s in { -1, 1 } do
			local x = s * (W / 2 - 2.2)
			P(V(0.4, H - 4, 2.6), CF(x, (H - 4) / 2, z), STEEL, M.Metal) P(V(2.6, H - 4, 0.4), CF(x, (H - 4) / 2, z - 1.2), STEEL, M.Metal) P(V(2.6, H - 4, 0.4), CF(x, (H - 4) / 2, z + 1.2), STEEL, M.Metal)
			P(V(3.6, 1, 3.6), CF(x, 0.5, z), DARK, M.Metal)
		end
		local n = 12
		for i = 0, n - 1 do
			local a, b = -W / 2 + 2 + (W - 4) * i / n, -W / 2 + 2 + (W - 4) * (i + 1) / n
			local lo = function(x) return arc(x) - 5 * (1 - (x / (W / 2)) ^ 4) - 0.6 end
			beam(V(a, arc(a), z), V(b, arc(b), z), 0.8, STEEL, M.Metal, { noshadow = true })
			beam(V(a, lo(a), z), V(b, lo(b), z), 0.7, STEEL, M.Metal, { noshadow = true })
			beam(V(a, i % 2 == 0 and arc(a) or lo(a), z), V(b, i % 2 == 0 and lo(b) or arc(b), z), 0.4, STEEL, M.Metal, { noshadow = true })
		end
	end
	for i = 0, 9 do
		local a, b = -W / 2 + W * i / 10, -W / 2 + W * (i + 1) / 10
		local pa, pb = V(a, arc(a) + 0.8, 0), V(b, arc(b) + 0.8, 0)
		local y = pb - pa
		P(V(y.Magnitude + 0.3, 0.6, D + 2), CFrame.fromMatrix((pa + pb) / 2, y.Unit, V(0, 0, 1):Cross(y.Unit).Unit), C3(74, 80, 78), M.Metal)
	end
	-- лампы-колокола
	for _, x in { -26, 26 } do
		for f = 0, 3 do
			local z = -52 + f * 34
			beam(V(x, 34, z), V(x, 50, z), 0.18, INK, M.Metal, { noshadow = true })
			cyl(2.2, 0.8, CF(x, 33.6, z), OLIVE:Lerp(INK, 0.35), M.Metal, { noshadow = true }) cyl(1.2, 1.4, CF(x, 34.6, z), DARK, M.Metal, { noshadow = true })
			local b = cyl(1.8, 0.2, CF(x, 33.15, z), C3(255, 238, 206), M.Neon, { noshadow = true })
			local at = Instance.new("Attachment") at.Parent = b at.WorldCFrame = CF(Room.at + V(x, 32.8, z)) * CFrame.Angles(rad(-90), 0, 0)
			lamp("SpotLight", at, { Color = C3(255, 226, 184), Brightness = 2.3, Range = 60, Angle = 112, Face = Enum.NormalId.Front, Shadows = false })
		end
	end
	-- ворота: две створки, между ними день
	local gz = -D / 2
	local gap = 15
	P(V(W, 20, 2), CF(0, H + 2, gz), WALL, M.Metal)
	for _, s in { -1, 1 } do
		P(V(16, H, 2), CF(s * (W / 2 - 8), H / 2, gz), WALL, M.Metal)
		local w = W / 2 - 16 - gap
		local x = s * (gap + w / 2)
		P(V(w, 38, 1.4), CF(x, 19, gz + 1.6), C3(122, 136, 108), M.Metal)
		for i = 0, 6 do P(V(0.8, 38, 0.8), CF(s * (gap + 0.6 + i * (w - 1.2) / 6), 19, gz + 2.6), C3(104, 117, 92), M.Metal) end
		for _, y in { 4, 14, 26, 37 } do P(V(w, 1.1, 1), CF(x, y, gz + 2.7), C3(104, 117, 92), M.Metal) end
		for i = 0, 8 do P(V(w / 9, 2.2, 0.3), CF(s * (gap + (i + 0.5) * w / 9), 1.3, gz + 3.2), i % 2 == 0 and YEL or INK, M.SmoothPlastic) end
		P(V(0.6, 38, 1.8), CF(s * gap, 19, gz + 1.7), DARK, M.Metal)
	end
	P(V(W, 1.6, 3), CF(0, 38.8, gz + 1.6), DARK, M.Metal) P(V(W, 0.3, 2), CF(0, 0.15, gz + 1.8), DARK, M.Metal)
	P(V(120, 70, 1), CF(0, 34, gz - 46), C3(132, 168, 200), M.Neon, { noshadow = true }) -- небо за воротами
	P(V(150, 2, 60), CF(0, -1.2, gz - 28), C3(150, 146, 134), M.Concrete)
	local sun = P(V(1, 1, 1), CF(-6, 46, gz - 38), C3(255, 255, 255), nil, { t = 1, noshadow = true })
	sun.CFrame = CFrame.lookAt(sun.Position, Room.at + V(4, 0, -26))
	lamp("SpotLight", sun, { Color = C3(255, 244, 224), Brightness = 9, Range = 60, Angle = 60, Face = Enum.NormalId.Front, Shadows = true })
	-- прожекторы на вещь: тёплый ключ, холодный сзади
	local function key(pos, to, col, br, rg, an, sh) local q = P(V(1, 1, 1), CF(pos), DARK, nil, { t = 1, noshadow = true }) q.CFrame = CFrame.lookAt(Room.at + pos, Room.at + to) return lamp("SpotLight", q, { Color = col, Brightness = br, Range = rg, Angle = an, Face = Enum.NormalId.Front, Shadows = sh }) end
	Room.keys = { key(V(-24, 30, 34), V(0, 3, 0), C3(255, 240, 216), 2.6, 60, 62, true), key(V(30, 24, 24), V(0, 3, 0), C3(214, 226, 240), 1.3, 60, 70, false), key(V(10, 30, -34), V(0, 5, 0), C3(198, 220, 255), 2.8, 60, 64, false) }
	for _, s in { -1, 1 } do key(V(s * 18, 30, -34), V(s * 36, 12, -85), C3(255, 236, 208), 2.4, 60, 84, false) key(V(s * 30, 28, 6), V(s * 66, 10, -14), C3(255, 236, 208), 1.7, 60, 90, false) end -- подсветить ворота и стены
	-- вещи по углам: слева стойка с оружием и верстак, справа ящики и бочки
	local lx = -W / 2 + 4.6
	P(V(0.6, 8, 17), CF(lx - 2.2, 6.5, -22), C3(92, 74, 54), M.WoodPlanks)
	for _, y in { 4.4, 7.4 } do P(V(1.6, 0.3, 17), CF(lx - 1.4, y, -22), DARK, M.Metal) end
	for i, id in { "ak74m", "m4", "svd", "ak12", "shotgun", "m249", "pkm", "pp19" } do gun(id, CF(lx - 1.1, i % 2 == 0 and 8.3 or 5.3, -28.4 + (i - 1) // 2 * 4.4) * CFrame.Angles(0, rad(180), rad(8))) end
	P(V(5, 0.5, 14), CF(lx, 4.2, 0), C3(112, 88, 62), M.WoodPlanks)
	for _, s in { -1, 1 } do for _, x in { -1, 1 } do P(V(0.5, 4, 0.5), CF(lx + x * 2, 2, s * 6.4), DARK, M.Metal) end end
	P(V(4.6, 3.4, 5), CF(lx, 1.9, 3.6), C3(132, 40, 32), M.Metal) for i = 0, 2 do P(V(0.2, 0.9, 4.4), CF(lx + 2.35, 0.9 + i * 1.05, 3.6), C3(112, 32, 26), M.Metal) P(V(0.3, 0.14, 1.6), CF(lx + 2.55, 1.1 + i * 1.05, 3.6), STEEL, M.Metal) end
	gun("wrench", CF(lx, 4.55, -3) * CFrame.Angles(0, rad(40), rad(90))) gun("hammer", CF(lx + 0.4, 4.7, -5.4) * CFrame.Angles(0, rad(96), 0)) gun("saw", CF(lx, 5.1, 3.6) * CFrame.Angles(0, rad(70), 0))
	crate(-W / 2 + 8, 18, 7, 4, 4, 6) crate(-W / 2 + 9, 27, 5, 3.4, 4, -12, C3(96, 90, 70))
	local rx = W / 2 - 9
	crate(rx, -34, 9, 5, 5, 4) crate(rx - 9, -38, 6, 4, 4, -14, C3(96, 90, 70)) crate(rx, -24, 7, 4, 5, 90) crate(rx - 1, 16, 8, 4.6, 4.6, -8, C3(74, 82, 58))
	for i, q in { { rx + 2, -10, C3(58, 88, 66) }, { rx - 0.6, -9.4, C3(58, 88, 66) }, { rx + 1.4, -7.2, C3(150, 60, 42) }, { rx - 2.6, -6.6, C3(72, 78, 84) }, { rx - 6, 26, C3(150, 60, 42) }, { rx - 3.4, 27, C3(58, 88, 66) } } do barrel(q[1], q[2], q[3], i * 40) end
	-- запасные катки и ящики со снарядами у ворот
	for i = 0, 4 do cyl(1.7, 0.9, CF(-40 + i * 1.02, 1.7, -68) * CFrame.Angles(0, 0, rad(90)), i % 2 == 0 and DARK or C3(60, 63, 62), M.Metal) end
	for i = 0, 2 do crate(36 + i * 6.4, -68, 5.6, 2, 2.6, i * 7 - 6) end
	-- мостик с перилами вдоль левой стены, лестница
	for _, s in { -1, 1 } do
		local x = s * (W / 2 - 8)
		P(V(9, 0.5, 96), CF(x, 17, -26), C3(96, 100, 98), M.DiamondPlate) P(V(0.5, 1.2, 96), CF(x - s * 4.5, 16.8, -26), YEL, M.Metal)
		for i = 0, 12 do local z = -73 + i * 7.8 P(V(0.25, 3.6, 0.25), CF(x - s * 4.4, 19, z), YEL, M.Metal, { noshadow = true }) if i % 3 == 0 then beam(V(x - s * 4, 16.6, z), V(s * (W / 2 - 1), 10.5, z), 0.5, STEEL, M.Metal) end end
		for _, y in { 19, 20.8 } do P(V(0.22, 0.22, 96), CF(x - s * 4.4, y, -26), YEL, M.Metal, { noshadow = true }) end
		-- трубы и кабели по стене
		for k, q in { { 12.2, 0.55, C3(150, 60, 42) }, { 13.6, 0.4, C3(70, 104, 124) }, { 14.6, 0.28, C3(58, 60, 60) } } do
			cyl(q[2], D - 6, CF(s * (W / 2 - 1.4), q[1], 0) * CFrame.Angles(rad(90), 0, 0), q[3], M.Metal, { noshadow = true })
			for i = 0, 9 do cyl(q[2] + 0.12, 0.5, CF(s * (W / 2 - 1.4), q[1], -76 + i * 17 + k * 2) * CFrame.Angles(rad(90), 0, 0), q[3]:Lerp(INK, 0.35), M.Metal, { noshadow = true }) end
		end
		-- щитки, огнетушители, лампы на стене
		for i, z in { -56, -8, 34 } do
			local c = CF(s * (W / 2 - 1.5), 5.4, z)
			P(V(1, 4.4, 3), c, C3(122, 130, 120), M.Metal) P(V(1.1, 4, 0.12), c * CF(0, 0, 0), INK, M.Metal) for k = 0, 3 do P(V(1.14, 0.16, 1), c * CF(0, 1.4 - k * 0.3, 0.8), INK, M.Metal, { noshadow = true }) end
			P(V(1.14, 0.9, 0.9), c * CF(0, -0.8, -0.8) * CFrame.Angles(rad(45), 0, 0), YEL, M.SmoothPlastic, { noshadow = true })
			cyl(0.42, 2, CF(s * (W / 2 - 1.8), 3, z + 3.4), C3(178, 40, 30), M.SmoothPlastic, { r = 0.06 }) cyl(0.16, 0.5, CF(s * (W / 2 - 1.8), 4.2, z + 3.4), INK, M.Metal) beam(V(s * (W / 2 - 1.8), 4.3, z + 3.4), V(s * (W / 2 - 2.3), 3, z + 3.8), 0.12, INK, M.SmoothPlastic)
			local w = P(V(0.6, 0.6, 4), CF(s * (W / 2 - 1.6), 23.5, z), C3(236, 244, 250), M.Neon, { noshadow = true }) P(V(0.9, 0.3, 4.4), CF(s * (W / 2 - 1.5), 24, z), DARK, M.Metal, { noshadow = true })
			lamp("PointLight", w, { Color = C3(226, 236, 246), Brightness = 1.5, Range = 34, Shadows = false })
		end
	end
	for i = 0, 11 do P(V(5, 0.3, 1.3), CF(-W / 2 + 15 + 0.2, 1.4 + i * 1.42, 38.5 - i * 1.5), C3(96, 100, 98), M.DiamondPlate) end
	for _, x in { -2.6, 2.6 } do beam(V(-W / 2 + 15.2 + x, 0.4, 39.8), V(-W / 2 + 15.2 + x, 17.2, 21.6), 0.5, YEL, M.Metal) beam(V(-W / 2 + 15.2 + x, 4, 39.8), V(-W / 2 + 15.2 + x, 20.8, 21.6), 0.2, YEL, M.Metal, { noshadow = true }) for i = 0, 3 do P(V(0.2, 3.6, 0.2), CF(-W / 2 + 15.2 + x, 2.4 + i * 5.2, 39.4 - i * 5.6), YEL, M.Metal, { noshadow = true }) end end
	-- кран под фермами: балка на рельсах, тележка, крюк
	for _, s in { -1, 1 } do P(V(1.4, 1.6, D - 8), CF(s * (W / 2 - 5.2), 31.4, 0), C3(116, 96, 40), M.Metal, { noshadow = true }) end
	P(V(W - 10, 2.2, 1.6), CF(0, 33.2, -58), YEL, M.Metal) P(V(W - 10, 0.4, 2.4), CF(0, 32, -58), YEL:Lerp(INK, 0.25), M.Metal)
	for i = 0, 13 do P(V(1.4, 1.2, 1.66), CF(-54 + i * 8.3, 33.2, -58) * CFrame.Angles(0, 0, rad(-28)), INK, M.Metal, { noshadow = true }) end
	P(V(5, 2, 4), CF(24, 31, -58), DARK, M.Metal) for _, x in { -0.5, 0.5 } do beam(V(24 + x, 30, -58), V(24 + x, 24, -58), 0.14, INK, M.Metal, { noshadow = true }) end
	P(V(1.8, 1.6, 1), CF(24, 23.6, -58), YEL, M.Metal) for i = 0, 6 do local a, b = rad(200 + i * 32), rad(232 + i * 32) beam(V(24 + math.cos(a) * 0.8, 21.6 + math.sin(a) * 0.8, -58), V(24 + math.cos(b) * 0.8, 21.6 + math.sin(b) * 0.8, -58), 0.34, STEEL, M.Metal) end
	-- полки с ящиками, канистрами и снарядами справа у стены
	for _, z in { -52, -44 } do
		local x = W / 2 - 5
		for _, y in { 0.5, 4.2, 7.9 } do P(V(4.4, 0.3, 7.4), CF(x, y, z), C3(110, 84, 44), M.Metal) end
		for _, q in { { -2, -3.5 }, { 2, -3.5 }, { -2, 3.5 }, { 2, 3.5 } } do P(V(0.35, 11, 0.35), CF(x + q[1], 5.5, z + q[2]), C3(52, 72, 92), M.Metal) end
		for i = 0, 2 do P(V(2.6, 1.8, 1.9), CF(x, 1.6, z - 2.3 + i * 2.3), OLIVE, M.WoodPlanks) P(V(1.6, 2, 0.8), CF(x - 0.6, 5.4, z - 2.6 + i * 1.1), C3(74, 92, 58), M.Metal) P(V(0.5, 0.3, 0.5), CF(x - 0.6, 6.5, z - 2.6 + i * 1.1), INK, M.Metal) end
		for i = 0, 4 do cyl(0.3, 2.4, CF(x - 0.8, 9.3, z - 2.6 + i * 1.1), C3(196, 158, 74), M.Metal, { r = 0.12 }) cyl(0.27, 0.8, CF(x - 0.8, 10.8, z - 2.6 + i * 1.1), i % 2 == 0 and C3(70, 84, 56) or C3(48, 50, 52), M.Metal) end
	end
	-- катки и шины стопками, домкраты, тележка с инструментом, шланг, лампа-переноска
	for i, q in { { -44, 36, 4 }, { -49, 33, 3 }, { 47, 34, 4 } } do for k = 0, q[3] - 1 do cyl(2.1, 1.2, CF(q[1], 0.6 + k * 1.24, q[2]), C3(34, 34, 34), M.SmoothPlastic) cyl(1.1, 1.24, CF(q[1], 0.6 + k * 1.24, q[2]), i == 3 and C3(92, 100, 70) or DARK, M.Metal, { noshadow = true }) end end
	local tc = CF(33, 0, -10) * CFrame.Angles(0, rad(24), 0)
	P(V(4.6, 0.2, 2.6), tc * CF(0, 3.4, 0), C3(150, 44, 34), M.Metal) P(V(4.4, 2.4, 2.4), tc * CF(0, 2.1, 0), C3(134, 38, 30), M.Metal) for i = 0, 2 do P(V(4, 0.62, 0.1), tc * CF(0, 1.3 + i * 0.76, 1.24), C3(110, 30, 24), M.Metal, { noshadow = true }) P(V(1.4, 0.12, 0.2), tc * CF(0, 1.46 + i * 0.76, 1.34), STEEL, M.Metal, { noshadow = true }) end
	for _, x in { -1.9, 1.9 } do for _, z in { -0.9, 0.9 } do cyl(0.42, 0.3, tc * CF(x, 0.42, z) * CFrame.Angles(rad(90), 0, 0), INK, M.SmoothPlastic) end end
	gun("wrench", tc * CF(-1, 3.62, 0) * CFrame.Angles(0, rad(20), rad(90))) gun("saw", tc * CF(1, 4, 0) * CFrame.Angles(0, rad(100), 0))
	-- краска на полу: номера стоянок и стрелки к воротам
	for i = 0, 2 do for _, s in { -1, 1 } do P(V(3.4, 0.04, 0.9), CF(s * 1.15, 0.035, -44 - i * 9) * CFrame.Angles(0, rad(s * 42), 0), C3(206, 204, 196), M.SmoothPlastic, { noshadow = true, t = 0.25 }) end end
	for _, s in { -1, 1 } do for _, z in { -58, -28 } do P(V(17, 0.05, 0.4), CF(s * 45, 0.03, z), C3(206, 204, 196), M.SmoothPlastic, { noshadow = true }) end end
	-- полотнища сторон под крышей
	for _, s in { -1, 1 } do local col = s < 0 and C3(150, 34, 30) or C3(36, 76, 142) P(V(9, 13, 0.16), CF(s * 47, 29.6, gz + 3.2), col, M.Fabric) P(V(9.4, 0.4, 0.4), CF(s * 47, 36.2, gz + 3.2), DARK, M.Metal) P(V(9, 0.7, 0.2), CF(s * 47, 23.6, gz + 3.2), C3(206, 170, 82), M.Fabric) P(V(5.4, 5.4, 0.2), CF(s * 47, 30, gz + 3.25) * CFrame.Angles(0, 0, rad(45)), C3(226, 222, 206), M.Fabric) P(V(4.2, 4.2, 0.24), CF(s * 47, 30, gz + 3.25) * CFrame.Angles(0, 0, rad(45)), col, M.Fabric) end
	-- за воротами видно взлётную полосу, холмы и вышку
	for i = 0, 5 do P(V(1.6, 0.06, 6), CF(0, -0.15, gz - 6 - i * 9), C3(226, 224, 214), M.SmoothPlastic, { noshadow = true }) end
	for i, q in { { -34, 12, 46 }, { 6, 8, 40 }, { 38, 15, 50 } } do P(V(q[3], q[2] * 2, 2), CF(q[1], 0, gz - 44 + i * 0.3), C3(176 + i * 8, 186 + i * 6, 150 + i * 8), M.SmoothPlastic, { noshadow = true }) end
	P(V(2, 20, 2), CF(10, 10, gz - 40), C3(150, 146, 134), M.Concrete, { noshadow = true }) P(V(6, 4, 5), CF(10, 21, gz - 40), C3(92, 120, 134), M.Glass, { noshadow = true, r = 0.2 }) P(V(7, 0.6, 6), CF(10, 23.3, gz - 40), DARK, M.Metal, { noshadow = true })
	-- машины на стоянках и двое бойцов: ангар живой
	task.spawn(function()
		local ok, MV = pcall(require, script.Parent.MachineView) local Cat = require(RS.Shared.Catalog)
		if ok then for _, q in { { "m1151", -46, -43, 150 }, { "btr82", 46, -43, 206 } } do local m = MV.build(Cat.spec(q[1])) m.model.Parent = home MV.place(m, CF(Room.at + V(q[2], 0, q[3])) * CFrame.Angles(0, rad(q[4]), 0)) end end
		local body = RS:WaitForChild("Body", 10)
		if body then for _, q in { { "army:les", "ak74m", -W / 2 + 12, -2, -70 }, { "marine:noch", "m4", 31, -34, 150 } } do local m = body:Clone() m:SetAttribute("Suit", q[1]) m:SetAttribute("Gun", q[2]) m.HumanoidRootPart.Anchored = true m.HumanoidRootPart.CFrame = CF(Room.at + V(q[3], 3.1, q[4])) * CFrame.Angles(0, rad(q[5]), 0) m.Parent = home game:GetService("CollectionService"):AddTag(m, "Man") end end
	end)
	home.Parent = nil
	return home
end
-- включить ангар: сам зал, его воздух и размытие дали. Прежний свет улицы возвращается при выходе
local keep, dof
function Room.light(on: boolean)
	Room.build()
	if on == (keep ~= nil) then return end
	if on then
		keep = { Ambient = L.Ambient, OutdoorAmbient = L.OutdoorAmbient, Brightness = L.Brightness, ExposureCompensation = L.ExposureCompensation, EnvironmentDiffuseScale = L.EnvironmentDiffuseScale }
		L.Ambient, L.OutdoorAmbient, L.Brightness, L.ExposureCompensation, L.EnvironmentDiffuseScale = C3(126, 126, 128), C3(126, 126, 128), 0, 0.02, 0.45
		local a = L:FindFirstChildOfClass("Atmosphere") if a then keep.air = { a, a.Density } a.Density = 0.05 end
		dof = Instance.new("DepthOfFieldEffect") dof.NearIntensity, dof.FarIntensity = 0, 0.32 dof.Parent = L
		home.Parent = workspace -- не в камере: там лампы не светят
	else
		local air = keep.air keep.air = nil
		for k, v in keep do (L :: any)[k] = v end
		if air then air[1].Density = air[2] end
		keep = nil dof:Destroy() home.Parent = nil
	end
end
-- сила прожекторов: технике нужно меньше света, она выше и ближе к лампам
function Room.key(k: number) for i, l in Room.keys or {} do l.Brightness = ({ 2.6, 1.3, 2.8 })[i] * k end end
function Room.focus(dist: number, r: number) if dof then dof.FocusDistance, dof.InFocusRadius = dist, r end end
-- круг поворачивается вместе с вещью
function Room.turn(a: number)
	local c = CF(Room.at) * CFrame.Angles(0, a, 0)
	for _, q in Room.disc do q.p.CFrame = c * q.o end
end
return Room
