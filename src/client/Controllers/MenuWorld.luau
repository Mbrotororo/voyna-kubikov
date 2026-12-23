-- Аэродром вокруг ангара: всё настоящее и объёмное. Бетон, полоса, постройки базы, самолёты на стоянке, машины, лес, холмы и горы.
-- Начало в середине круга ангара, ворота смотрят в −Z. Одно и то же место видно и из ворот (MenuRoom), и на лётном поле (MenuField).
-- World.show(true, поле) показывает: поле=true ставит бетон под ноги, иначе он начинается за воротами. World.step(dt) двигает машины, радар, птиц и огни.
local RS = game:GetService("ReplicatedStorage")
local L = game:GetService("Lighting")
local Flags = require(script.Parent.Flags)
local World = { at = Vector3.new(16000, 60, 0), pad = Vector3.new(0, 0, -226) } -- pad: где стоит круг для самолётов
local V, CF, C3, rad = Vector3.new, CFrame.new, Color3.fromRGB, math.rad
local home: Model
local floor: Part, seams: Folder
local steps = {}
local near = {} -- что убирать, если на круге большая машина: { деталь, расстояние до круга }
local R = Random.new(11)
local at = CF(World.at)

local function part(size, cf, col, mat, parent)
	local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size, p.CFrame, p.Color, p.Material, p.TopSurface, p.BottomSurface = size, at * cf, col, mat, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth p.Parent = parent or home
	return p
end
local art, plan
local function put(name, x, z, yaw, y, s)
	local src = art and art:FindFirstChild(name)
	if not src then return end
	local m = src:Clone() local q = plan.art[name] s = s or 1
	m.Size *= s
	local c = at * CF(x, y or 0, z) * CFrame.Angles(0, rad(yaw or 0), 0)
	m.CFrame = c * CF(q[3] * s, q[4] * s, q[5] * s)
	m.Parent = home
	return m, c * CF(q[3] * s, q[4] * s, q[5] * s), c
end
local function flag(x, z, side)
	put("pole", x, z)
	local step = Flags.new(home, at * CF(x, 0, z), side)
	table.insert(steps, function(t) step(t, at * CF(x, 0, z)) end)
end
-- красный огонёк на высоком: вспыхивает раз в полторы секунды
local lamps = 0
local function beacon(x, y, z)
	local p = part(V(1.1, 1.1, 1.1), CF(x, y, z), C3(255, 50, 34), Enum.Material.Neon) p.Shape = Enum.PartType.Ball
	lamps += 1 local k = lamps * 0.37
	table.insert(steps, function(t) p.Transparency = (t + k) % 1.6 < 0.3 and 0 or 1 end)
end
local function machine(id, x, z, yaw, y)
	local MV, Cat = require(script.Parent.MachineView), require(RS.Shared.Catalog)
	local ok, m = pcall(function() local m = MV.build(Cat.spec(id)) m.model.Parent = home MV.place(m, at * CF(x, y or 0, z) * CFrame.Angles(0, rad(yaw), 0)) return m end)
	if not ok then warn("[Аэродром] " .. id .. ": " .. tostring(m)) return end
	table.insert(near, { m.model, (V(x, 0, z) - World.pad).Magnitude })
	return m, MV
end
-- колонна на дальней полосе: едут то в одну, то в другую сторону
local function traffic()
	local MV, Cat = require(script.Parent.MachineView), require(RS.Shared.Catalog)
	for i, id in { "m1151", "btr80", "t90m" } do
		local ok, m = pcall(function() local m = MV.build(Cat.spec(id)) m.model.Parent = home return m end)
		if ok then
			local dir, x, rest = i % 2 == 0 and 1 or -1, 900, i * 5 - 4
			local v = ({ 34, 27, 20 })[i]
			local z = -372 + i * 9
			MV.place(m, at * CF(0, -200, z))
			table.insert(steps, function(_, dt)
				if x > 620 then rest -= dt if rest > 0 then return end rest = 4 + R:NextNumber() * 9 dir = -dir x = -620 end
				x += v * dt
				MV.place(m, at * CF(x * dir, 0, z) * CFrame.Angles(0, rad(dir > 0 and -90 or 90), 0))
			end)
		end
		task.wait()
	end
end
-- стая птиц: крылья машут, иногда планируют
local function birds()
	local f = Instance.new("Folder") f.Name = "Птицы" f.Parent = home
	local all = {}
	for i = 1, 9 do
		local b = {} for k = 1, 3 do local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false p.Size = k == 1 and V(0.5, 0.45, 2.1) or V(2.6, 0.1, 0.8) p.Color, p.Material = C3(34, 32, 36), Enum.Material.SmoothPlastic p.Parent = f b[k] = p end
		all[i] = { b = b, dx = -math.abs(i - 5) * 7 - R:NextNumber() * 3, dy = R:NextNumber() * 4, dz = (i - 5) * 6, f = R:NextNumber() * 6 }
	end
	table.insert(steps, function(t)
		local k = (t % 60) / 44 -- 44 секунды летят, потом небо отдыхает
		for _, q in all do
			local c = at * CF(-420 + k * 900 + q.dx, 96 + math.sin(t * 0.5 + q.f) * 3 + q.dy + k * 24, -430 + q.dz) * CFrame.Angles(0, rad(-90), 0)
			local glide = math.noise(t * 0.3, q.f) > 0.12
			local a = glide and 0.12 or math.sin(t * 9 + q.f) * 0.75
			q.b[1].CFrame = c
			for s = 2, 3 do local sd = s == 2 and -1 or 1 q.b[s].CFrame = c * CFrame.Angles(0, 0, sd * a) * CF(sd * 1.4, 0, 0) end
		end
	end)
end
function World.build()
	if home then return home end
	home = Instance.new("Model") home.Name = "Аэродром" home.WorldPivot = at
	art, plan = RS:WaitForChild("BaseArt", 20), require(RS.Shared.BasePlan) :: any
	-- бетон одним куском: на отдельных плитах свет ложится полосами
	floor = part(V(2048, 2, 2048), CF(0, -1, 0), C3(116, 108, 105), Enum.Material.Concrete)
	seams = Instance.new("Folder") seams.Name = "Швы" seams.Parent = home
	local SEAM, WHITE, YEL = C3(92, 86, 84), C3(196, 192, 182), C3(206, 158, 44)
	for i = -5, 5 do part(V(0.5, 0.06, 1400), CF(i * 75, 0, 214), SEAM, Enum.Material.Concrete, seams) end
	for k = -5, 9 do part(V(900, 0.06, 0.5), CF(0, 0, -86 - 26 + k * 75), SEAM, Enum.Material.Concrete, seams) end
	-- полоса позади стоянки, по ней ездят машины
	part(V(1900, 0.3, 58), CF(0, -0.08, -358), C3(64, 63, 64), Enum.Material.Asphalt)
	for _, z in { -331, -385 } do part(V(1900, 0.1, 0.9), CF(0, 0.06, z), WHITE, Enum.Material.Concrete) end
	for i = -14, 14 do part(V(26, 0.1, 1.1), CF(i * 60, 0.06, -358), WHITE, Enum.Material.Concrete) end
	part(V(1.2, 0.08, 246), CF(0, 0.02, -207), YEL, Enum.Material.Concrete)
	for _, s in { -1, 1 } do part(V(0.9, 0.08, 246), CF(s * 150, 0.02, -207), WHITE, Enum.Material.Concrete) end
	-- трава за стеной до холмов
	for i = -1, 1 do part(V(1400, 2, 900), CF(i * 1400, -1.4, -486 - 450), C3(50, 56, 28), Enum.Material.Grass) end
	-- постройки
	for _, z in { -196, -272 } do for _, n in { "shelter", "sgate" } do put(n, -196, z, -90) end end
	for _, x in { -168, -88 } do for _, n in { "shelter", "sgate" } do put(n, x, -432, 180) end end
	for _, n in { "shelter", "sgate" } do put(n, 208, -300, 90) end
	put("tower", 96, -432, 0, 0, 1.15) put("hut", 186, -432, 90) put("hut", 204, -226, 90) put("tanks", 214, -150, 20)
	put("radar", 14, -434, 20)
	local top, tc, base = put("radartop", 14, -434, 40, 11.5)
	if top then local o, rel = base:ToObjectSpace(tc), at:ToObjectSpace(base) table.insert(steps, function(t) top.CFrame = at * rel * CFrame.Angles(0, t * 0.55, 0) * o end) end
	for _, q in { { "truck", 60, -424, 200 }, { "truck", 146, -416, 78 }, { "crates", -34, -420, 10 }, { "crates", 128, -170, 40 }, { "crates", -132, -236, -20 }, { "socket", -132, -304, 70 }, { "bags", -40, -404, 0 }, { "bags", 44, -404, 0 } } do put(q[1], q[2], q[3], q[4]) end
	for _, q in { { -118, -150 }, { 132, -140 }, { -118, -322 }, { 118, -322 }, { -236, -420 }, { 246, -420 } } do put("mast", q[1], q[2], q[1] < 0 and 0 or 180) beacon(q[1], 53, q[2]) end
	beacon(96, 80, -432)
	for i = -17, 17 do put("wall", i * 20 + 0.01, -474) end
	for _, x in { -250, -42, 42, 250 } do put("watch", x, -466, 180) end
	for i = -5, 5 do if math.abs(i) > 1 then put("jersey", i * 12, -396, 0) end end
	flag(-30, -398, "red") flag(30, -398, "blue")
	-- холмы, горы и лес из Blender (tools/base/hills.py)
	local hills = RS:WaitForChild("HillsArt", 20)
	if hills then for _, t in hills:GetChildren() do local p = t:Clone() p.CFrame = at * t.CFrame p.Parent = home end end
	-- самолёты на стоянке, люди, колонна
	task.spawn(function()
		for _, q in { { "su25", 168, -196, 62 }, { "mig29", -170, -350, -62 }, { "f4", 176, -358, 118 }, { "mi24", -112, -398, -140 }, { "t90m", 62, -300, 24 }, { "btr82", 88, -306, 24 }, { "t90m", -66, -300, -24 }, { "m1151", -46, -312, -24 } } do machine(q[1], q[2], q[3], q[4]) task.wait() end
		if World.r then World.clear(World.r) end
		traffic()
	end)
	birds()
	home.Parent = nil
	return home
end
-- большой самолёт занимает и соседние места: мешающую технику убираем
function World.clear(r: number)
	World.r = r
	for _, q in near do q[1].Parent = q[2] > r + 34 and home or nil end
end
local keep, clouds
-- to: где начало аэродрома. Ангар и поле стоят в World.at, начальная комната в другом месте, туда всё переезжает целиком
function World.show(on: boolean, field: boolean?, to: Vector3?)
	World.build()
	if on then
		if not field then World.clear(0) World.r = nil end
		local want = CF(to or World.at)
		if want ~= at then home:PivotTo(want) at = want end
		floor.CFrame = at * CF(0, -1, field and 0 or -87 - 1024)
		seams.Parent = field and home or nil
		if not keep then
			keep = {}
			for _, k in { "Ambient", "OutdoorAmbient", "Brightness", "ExposureCompensation", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "ColorShift_Top", "ClockTime", "GeographicLatitude" } do keep[k] = (L :: any)[k] end
			local a = L:FindFirstChildOfClass("Atmosphere") if a then keep.air = { a, { Density = a.Density, Offset = a.Offset, Glare = a.Glare, Haze = a.Haze, Color = a.Color, Decay = a.Decay } } end
			local sr = L:FindFirstChildOfClass("SunRaysEffect") if sr then keep.sr = { sr, sr.Intensity, sr.Spread } end
			clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds") keep.cl = { clouds.Parent, clouds.Cover, clouds.Density, clouds.Color }
		end
		L.Ambient, L.OutdoorAmbient, L.Brightness, L.ExposureCompensation, L.EnvironmentDiffuseScale, L.ColorShift_Top = C3(120, 112, 116), C3(138, 128, 132), 2.6, 0.02, 0.4, C3(60, 34, 8)
		L.EnvironmentSpecularScale = 1
		L.ClockTime, L.GeographicLatitude = World.sun[1], World.sun[2]
		if keep.air then local a = keep.air[1] a.Density, a.Offset, a.Glare, a.Haze, a.Color, a.Decay = 0.12, 0, 0.1, 1.6, C3(226, 180, 156), C3(250, 140, 78) end
		if keep.sr then keep.sr[1].Intensity, keep.sr[1].Spread = 0.03, 0.4 end -- лучи видны, но машину не засвечивают
		clouds.Cover, clouds.Density, clouds.Color = 0.5, 0.12, C3(255, 214, 186) clouds.Parent = workspace.Terrain
		require(script.Parent.UiSky).plain(true)
		home.Parent = workspace
	elseif keep then
		local air, cl, sr = keep.air, keep.cl, keep.sr keep.air, keep.cl, keep.sr = nil, nil, nil
		if sr then sr[1].Intensity, sr[1].Spread = sr[2], sr[3] end
		for k, v in keep do (L :: any)[k] = v end
		if air then for k, v in air[2] do air[1][k] = v end end
		clouds.Cover, clouds.Density, clouds.Color = cl[2], cl[3], cl[4] clouds.Parent = cl[1]
		keep = nil home.Parent = nil
		require(script.Parent.UiSky).plain(false)
	end
end
World.sun = { 15.2, -42 } -- солнце впереди слева, над горами, как запечено в красках
local now = 0
function World.step(dt: number)
	now += dt
	for _, f in steps do f(now, dt) end
end
return World
