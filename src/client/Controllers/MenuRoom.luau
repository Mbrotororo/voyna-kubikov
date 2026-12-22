-- Ангар главного меню: готовая модель из Blender (tools/hangar), свет и тени в ней уже нарисованы. Поворотный круг крутится вместе с вещью.
-- Куски лежат в ReplicatedStorage.HangarArt, собирает их tools/studio/hangar.luau. Стоит высоко над картой, есть только у самого игрока.
-- Room.build() собирает один раз, Room.light(true) показывает зал и включает его воздух.
local RS = game:GetService("ReplicatedStorage")
local L = game:GetService("Lighting")
local Room = { at = Vector3.new(3000, 3000, 3000), top = 1.1 } -- top: высота круга над полом
local V, CF, C3, rad = Vector3.new, CFrame.new, Color3.fromRGB, math.rad
local home: Folder
local View = require(script.Parent.MenuView)
local Run = game:GetService("RunService")

function Room.build()
	if home then return end
	home = Instance.new("Folder") home.Name = "Ангар"
	Room.disc = {}
	local art = RS:WaitForChild("HangarArt", 20)
	if not art then warn("[Ангар] нет HangarArt: запусти tools/studio/hangar.luau в Studio") end
	for _, t in art and art:GetChildren() or {} do
		local p = t:Clone()
		p.CFrame = CF(Room.at) * t.CFrame
		p.Parent = home
		if t.Name == "disc" then table.insert(Room.disc, { p = p, o = t.CFrame }) end
	end
	-- прожекторы только на вещь: тёплый спереди, холодные сбоку и сзади
	local function key(pos, to, col, br, an, sh)
		local q = Instance.new("Part") q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow = true, false, false, false, false
		q.Size, q.Transparency, q.CFrame = V(1, 1, 1), 1, CFrame.lookAt(Room.at + pos, Room.at + to) q.Parent = home
		local l = Instance.new("SpotLight") l.Color, l.Brightness, l.Range, l.Angle, l.Face, l.Shadows = col, br, 60, an, Enum.NormalId.Front, sh l.Parent = q
		return l
	end
	Room.keys = { key(V(-24, 30, 34), V(0, 3, 0), C3(255, 240, 216), 2.6, 62, true), key(V(30, 24, 24), V(0, 3, 0), C3(214, 226, 240), 1.3, 70, false), key(V(-15, 20, -46), V(0, 4, 0), C3(255, 184, 112), 5, 60, false) }
	-- машина у ворот и двое бойцов: ангар живой
	task.spawn(function()
		local ok, MV = pcall(require, script.Parent.MachineView) local Cat = require(RS.Shared.Catalog)
		if ok then local m = MV.build(Cat.spec("m1151")) m.model.Parent = home MV.place(m, CF(Room.at + V(-27, 0, -62)) * CFrame.Angles(0, rad(150), 0)) end
		local body = RS:WaitForChild("Body", 10)
		if body then for _, q in { { "army:les", "ak74m", -17, -47, 60 }, { "marine:noch", "m4", 15, -58, 170 } } do
			local m = body:Clone() m:SetAttribute("Suit", q[1]) m:SetAttribute("Gun", q[2]) m.HumanoidRootPart.Anchored = true
			m.HumanoidRootPart.CFrame = CF(Room.at + V(q[3], 3.1, q[4])) * CFrame.Angles(0, rad(q[5]), 0) m.Parent = home m:AddTag("Man")
		end end
	end)
	-- за воротами живой вид: аэродром, горы, закат. Снят из точки (0, 10, 40), где стоит камера, поэтому продолжает пол
	local far = 145
	local back = Instance.new("Part") back.Name = "Вид" back.Anchored, back.CanCollide, back.CanQuery, back.CanTouch, back.CastShadow = true, false, false, false, false
	back.Size, back.Color, back.Material = V(far, far / 2.4, 0.4), C3(40, 34, 40), Enum.Material.SmoothPlastic
	back.CFrame = CF(Room.at + V(0, 10 + far * 0.1125, 40 - far)) back.Parent = home
	View.build(back)
	-- окна в створках ворот и под крышей слева (места из tools/hangar/room.py)
	for _, s in { -1, 1 } do for q = 0, 2 do View.window(CF(Room.at + V(s * (44.2 + q * 5.7), 23.6, -83.71 + q * 0.9)), 4.6, 5, false, home) end end
	for _, z0 in { -85, -34 } do for i = 0, 2 do View.window(CF(Room.at + V(-65.33, 32.5, z0 + 9 + i * 16.7)) * CFrame.Angles(0, rad(90), 0), 12.6, 9, true, home) end end
	-- солнце светит внутрь: пыль плавает в лучах
	local air = Instance.new("Part") air.Anchored, air.CanCollide, air.CanQuery, air.CanTouch, air.CastShadow, air.Transparency = true, false, false, false, false, 1
	air.Size, air.CFrame = V(70, 26, 70), CF(Room.at + V(-4, 15, -40)) air.Parent = home
	local e = Instance.new("ParticleEmitter") e.Texture = "rbxassetid://" .. string.format("%d", require(RS.Shared.SunArt).glow) e.LightEmission, e.LightInfluence, e.Rate, e.Lifetime = 1, 0, 26, NumberRange.new(7, 11)
	e.Speed, e.SpreadAngle, e.Size, e.Color = NumberRange.new(0.15, 0.6), Vector2.new(180, 180), NumberSequence.new(0.16, 0.24), ColorSequence.new(C3(255, 214, 150))
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.35), NumberSequenceKeypoint.new(0.7, 0.45), NumberSequenceKeypoint.new(1, 1) }) e.Parent = air
	Room.dust = e
	home.Parent = nil
	return home
end
-- включить ангар: сам зал, его воздух и размытие дали. Прежний свет улицы возвращается при выходе
local keep, dof, tick_
function Room.light(on: boolean)
	Room.build()
	if on == (keep ~= nil) then return end
	if on then
		keep = { Ambient = L.Ambient, OutdoorAmbient = L.OutdoorAmbient, Brightness = L.Brightness, ExposureCompensation = L.ExposureCompensation, EnvironmentDiffuseScale = L.EnvironmentDiffuseScale }
		L.Ambient, L.OutdoorAmbient, L.Brightness, L.ExposureCompensation, L.EnvironmentDiffuseScale = C3(126, 126, 128), C3(126, 126, 128), 0, 0.02, 0.45
		local a = L:FindFirstChildOfClass("Atmosphere") if a then keep.air = { a, a.Density } a.Density = 0.05 end
		local cc = L:FindFirstChildOfClass("ColorCorrectionEffect") if cc then keep.cc = cc cc.Enabled = false end -- зал и вид уже обработаны, второй раз краски не жмём
		dof = Instance.new("DepthOfFieldEffect") dof.NearIntensity, dof.FarIntensity = 0, 0.32 dof.Parent = L
		home.Parent = workspace -- не в камере: там лампы не светят
		tick_ = Run.RenderStepped:Connect(View.step)
		Room.dust:Emit(120)
	else
		tick_:Disconnect()
		local air = keep.air keep.air = nil
		if keep.cc then keep.cc.Enabled = true keep.cc = nil end
		for k, v in keep do (L :: any)[k] = v end
		if air then air[1].Density = air[2] end
		keep = nil dof:Destroy() home.Parent = nil
	end
end
-- сила прожекторов: технике нужно меньше света, она выше и ближе к лампам
function Room.key(k: number) for i, l in Room.keys or {} do l.Brightness = ({ 2.6, 1.3, 5 })[i] * k end end
function Room.focus(dist: number, r: number) if dof then dof.FocusDistance, dof.InFocusRadius = dist, r end end
-- круг поворачивается вместе с вещью
function Room.turn(a: number)
	local c = CF(Room.at) * CFrame.Angles(0, a, 0)
	for _, q in Room.disc do q.p.CFrame = c * q.o end
end
return Room
