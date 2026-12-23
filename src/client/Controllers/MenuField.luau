-- Лётное поле главного меню: самолёты и вертолёты осматривают здесь, на базе, которая видна из ворот ангара.
-- Кругом настоящий аэродром (MenuWorld): горы, лес, постройки, полоса. Здесь только круг и то, что стоит рядом с ним.
-- Field.fit(r) раздвигает площадку под машину радиусом r. Field.light(true) показывает поле, Field.turn(угол) крутит площадку.
local RS = game:GetService("ReplicatedStorage")
local L = game:GetService("Lighting")
local Run = game:GetService("RunService")
local World = require(script.Parent.MenuWorld)
local Field = { at = World.at + World.pad, top = 0.35 }
local V, CF, C3, rad = Vector3.new, CFrame.new, Color3.fromRGB, math.rad
local home: Folder, disc: Model
local list = {} -- { деталь, x, z, поворот, запас от круга, высота }
local keys = {}

local function part(size, cf, col, mat, shadow)
	local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, shadow == true
	p.Size, p.CFrame, p.Color, p.Material, p.TopSurface, p.BottomSurface = size, cf, col, mat, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth p.Parent = home
	return p
end
-- постройка базы: место задаётся стороной света от круга, расстояние растёт вместе с площадкой
local function put(art, plan, name, x, z, a, near, y)
	local src = art:FindFirstChild(name)
	if not src then return end
	local m = src:Clone() local q = plan.art[name]
	if name == "flag" then local s = m:FindFirstChildOfClass("SurfaceAppearance") if s then s.Color = x < 0 and C3(176, 44, 34) or C3(34, 84, 164) end end
	m.Parent = home
	table.insert(list, { p = m, x = x, z = z, a = a, near = near, o = CF(q[3], q[4] + (y or 0), q[5]) })
end
function Field.build()
	if home then return end
	home = Instance.new("Folder") home.Name = "Поле"
	local at = CF(Field.at)
	-- площадка: сталь с жёлто-чёрной кромкой, та же, что в ангаре
	disc = Instance.new("Model") disc.Name = "Круг" disc.Parent = home
	local ha = RS:WaitForChild("HangarArt", 20)
	for _, n in { "ring", "disc" } do local t = ha and ha:FindFirstChild(n) if t then local p = t:Clone() p.Parent = disc local s = p:FindFirstChildOfClass("SurfaceAppearance") if s then pcall(function() s.EmissiveStrength = 0 s.Color = C3(196, 190, 182) end) end end end
	local art, plan = RS:WaitForChild("BaseArt", 20), require(RS.Shared.BasePlan) :: any
	if art then
		put(art, plan, "truck", 0.72, -1.05, 78, 34) put(art, plan, "crates", -0.55, -1.0, 12, 26) put(art, plan, "crates", 1.2, -0.5, -40, 26)
	end
	-- живые: джип с экипажем и двое техников у самолёта
	task.spawn(function()
		local ok, MV = pcall(require, script.Parent.MachineView) local Cat = require(RS.Shared.Catalog)
		if ok then for _, q in { { "m1151", -0.95, -0.55, 130, 20 }, { "btr80", 0.98, -0.72, 215, 26 } } do
			local m = MV.build(Cat.spec(q[1])) m.model.Parent = home
			table.insert(list, { fn = function(cf) MV.place(m, cf) end, x = q[2], z = q[3], a = q[4], near = q[5] })
		end end
		local body = RS:WaitForChild("Body", 10)
		if body then for _, q in { { "army:les", "ak74m", -0.8, 0.35, 60, 6 }, { "marine:noch", "m4", 0.75, -0.5, 200, 7 }, { "army:les", "ak12", 0.9, -0.42, 140, 8 } } do
			local m = body:Clone() m:SetAttribute("Suit", q[1]) m:SetAttribute("Gun", q[2]) m.HumanoidRootPart.Anchored = true m.Parent = home m:AddTag("Man")
			table.insert(list, { fn = function(cf) m.HumanoidRootPart.CFrame = cf * CF(0, 3.05, 0) end, x = q[3], z = q[4], a = q[5], near = q[6] })
		end end
		if Field.r then Field.fit(Field.r) end
	end)
	-- прожекторы спереди: солнце светит в спину машине
	for _, q in { { -1.5, 1.5, 9, C3(240, 240, 238), 1.7 }, { 1.6, 1.3, 8, C3(206, 222, 246), 1.4 } } do
		local p = part(V(1, 1, 1), at, C3(255, 255, 255), Enum.Material.SmoothPlastic) p.Transparency = 1
		local l = Instance.new("SpotLight") l.Color, l.Brightness, l.Range, l.Angle, l.Face, l.Shadows = q[4], q[5], 120, 90, Enum.NormalId.Front, false l.Parent = p
		table.insert(keys, { p = p, x = q[1], z = q[2], y = q[3] })
	end
	home.Parent = nil
	return home
end
-- площадка под машину: r половина её длины
function Field.fit(r: number)
	Field.build() Field.r = r World.clear(r)
	local k = math.max(r * 2 * 1.12 / 46.6, 0.8)
	local at = CF(Field.at)
	for _, p in disc:GetChildren() do
		local s = RS.HangarArt[p.Name]
		p.Size = V(s.Size.X * k, s.Size.Y * 0.4, s.Size.Z * k)
		p:SetAttribute("y", s.Position.Y * 0.4 - 0.02)
	end
	Field.top = 0.45
	Field.turn(0)
	for _, q in list do
		local d = math.sqrt(q.x * q.x + q.z * q.z)
		local out = r * 1.12 + q.near
		local cf = at * CF(q.x / d * out * math.max(d, 1), 0, q.z / d * out * math.max(d, 1)) * CFrame.Angles(0, rad(q.a), 0)
		if q.fn then q.fn(cf) else q.p.CFrame = cf * q.o end
	end
	for _, q in keys do q.p.CFrame = CFrame.lookAt(Field.at + V(q.x * math.min(r, 60), q.y, q.z * math.min(r, 60)), Field.at + V(0, 16, 0)) end
end
local dof, tick_
function Field.light(on: boolean)
	Field.build()
	if on == (dof ~= nil) then return end
	World.show(on, true)
	if on then
		dof = Instance.new("DepthOfFieldEffect") dof.NearIntensity, dof.FarIntensity = 0, 0.12 dof.Parent = L
		home.Parent = workspace
		tick_ = Run.RenderStepped:Connect(World.step)
	else
		tick_:Disconnect() dof:Destroy() dof = nil
		home.Parent = nil
	end
end
function Field.key() end
function Field.focus(dist: number, r: number) if dof then dof.FocusDistance, dof.InFocusRadius = dist, r * 2 + 60 end end
function Field.turn(a: number)
	local c = CF(Field.at) * CFrame.Angles(0, a, 0)
	for _, p in disc:GetChildren() do p.CFrame = (p.Name == "disc" and c or CF(Field.at)) * CF(0, p:GetAttribute("y") or 0, 0) end
end
return Field
