-- Базы Красных и Синих: постройки, круг появления, стоянки с техникой, стороны игроков. План лежит в BasePlan (пишет tools/base/plan.py).
-- Base.point(сторона) место в круге, Base.spot(сторона) свободная стоянка, Base.side(игрок) сторона.
-- Без моделей (ReplicatedStorage.BaseArt) или с атрибутом Street у ReplicatedStorage всё остаётся на проверочной улице.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Map = require(RS.Shared.Map) :: any
local Ground = require(RS.Shared.Ground)
local Plan = require(RS.Shared.BasePlan) :: any
local Machine = require(script.Parent.Machine)
local Base = { order = 62, On = false, At = {} :: { [string]: CFrame } }
local V, rad = Vector3.new, math.rad
local TINT = { red = Color3.fromRGB(176, 44, 34), blue = Color3.fromRGB(34, 84, 164) }
local PAINT = { w = Color3.fromRGB(214, 212, 204), y = Color3.fromRGB(206, 158, 44) }
local CONC, ASPH = Color3.fromRGB(150, 148, 140), Color3.fromRGB(74, 75, 77)
local SIDES = { "red", "blue" }

local function place(side: string): CFrame
	local own = Map.Base and Map.Base[side]
	if own then return own end
	local x = side == "red" and -520 or 520
	return CFrame.new(x, Ground.height(x, 0), 0) * CFrame.Angles(0, rad(side == "red" and -90 or 90), 0)
end
local function part(home: Instance, cf: CFrame, size: Vector3, color: Color3, mat: Enum.Material, solid: boolean): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, solid, false, solid, false
	p.Size, p.CFrame, p.Color, p.Material = size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = home
	return p
end
local function build(side: string, art: Instance, home: Folder, hard: Folder)
	local at = Base.At[side]
	local f = Instance.new("Folder") f.Name = side f.Parent = home
	-- покрытие: бетон, полоса, дорога к воротам
	local run, ring = Plan.run, Plan.ring
	part(f, at * CFrame.new(0, -0.9, -14), V(398, 2, 272), CONC, Enum.Material.Concrete, true)
	part(f, at * CFrame.new(0, -0.86, run[1]), V(run[3], 2, run[2]), ASPH, Enum.Material.Asphalt, true)
	part(f, at * CFrame.new(0, -0.87, -250), V(40, 2, 200), ASPH, Enum.Material.Asphalt, true)
	for _, q in Plan.mark do part(f, at * CFrame.new(q[1], 0.11, q[2]), V(q[3], 0.1, q[4]), PAINT[q[5]] or TINT[side], Enum.Material.SmoothPlastic, false) end
	-- круги: лежачие цилиндры, каждый следующий чуть выше
	local function disc(x: number, z: number, r: number, top: number, color: Color3, mat: Enum.Material)
		local p = part(f, at * CFrame.new(x, top - 0.1, z) * CFrame.Angles(0, 0, rad(90)), V(0.2, r * 2, r * 2), color, mat, false)
		p.Shape = Enum.PartType.Cylinder
	end
	local x, z, r = ring[1], ring[2], ring[3]
	disc(x, z, r, 0.17, ASPH, Enum.Material.Asphalt)
	disc(x, z, r - 1, 0.19, TINT[side], Enum.Material.Asphalt)
	disc(x, z, r - 5, 0.21, ASPH, Enum.Material.Asphalt)
	disc(x, z, r / 2 + 1, 0.23, PAINT.w, Enum.Material.Asphalt)
	disc(x, z, r / 2, 0.25, ASPH, Enum.Material.Asphalt)
	for _, q in Plan.pads do
		disc(q[1], q[2], 30, 0.17, ASPH, Enum.Material.Asphalt)
		disc(q[1], q[2], 28, 0.19, PAINT.w, Enum.Material.Asphalt)
		disc(q[1], q[2], 26, 0.21, ASPH, Enum.Material.Asphalt)
		for _, d in { -5, 5 } do part(f, at * CFrame.new(q[1] + d, 0.18, q[2]), V(2, 0.12, 16), PAINT.w, Enum.Material.Asphalt, false) end
		part(f, at * CFrame.new(q[1], 0.18, q[2]), V(8, 0.12, 2), PAINT.w, Enum.Material.Asphalt, false)
	end
	-- постройки и твёрдые коробки вокруг них
	for _, q in Plan.list do
		local src = art:FindFirstChild(q[1])
		if not src then continue end
		local cf = at * CFrame.new(q[2], q[5], q[3]) * CFrame.Angles(0, rad(q[4]), 0)
		local a = Plan.art[q[1]]
		local m = src:Clone()
		m.CFrame = cf * CFrame.new(a[3], a[4], a[5])
		if q[1] == "flag" then local s = m:FindFirstChildOfClass("SurfaceAppearance") if s then s.Color = TINT[side] end m.Transparency = 1 m:SetAttribute("At", cf) m:SetAttribute("Side", side) m:AddTag("Flag") end
		m.Parent = f
		for _, b in Plan.solid[q[1]] or {} do
			local p = part(hard, cf * CFrame.new(b[1], b[2], b[3]), V(b[4], b[5], b[6]), CONC, Enum.Material.Concrete, true)
			p.Transparency = 1
		end
	end
end

-- ---------- стороны и появление ----------
function Base.side(p: Player): string return p:GetAttribute("Side") or "red" end
function Base.point(side: string): CFrame
	if not Base.On then return CFrame.new(Map.Spawn + V(math.random(-9, 9), 1, math.random(-5, 5))) end
	local ring = Plan.ring
	local a, r = math.random() * math.pi * 2, math.sqrt(math.random()) * (ring[3] - 8)
	return Base.At[side] * CFrame.new(ring[1] + math.cos(a) * r, 4, ring[2] + math.sin(a) * r)
end
local function busy(at: Vector3, r: number): boolean
	for _, m in Machine.All do if (m.cf.Position - at).Magnitude < r then return true end end
	for _, p in Players:GetPlayers() do
		local c = p.Character
		local h = c and c:FindFirstChild("HumanoidRootPart")
		if h and (h.Position - at).Magnitude < 9 then return true end
	end
	return false
end
-- самолёты встают на полосу носом вдоль неё, вертолёты на площадки
local function air(side: string, kind: string, big: boolean): CFrame?
	local at, run = Base.At[side], Plan.run
	if kind == "heli" then
		for _, q in Plan.pads do local cf = at * CFrame.new(q[1], 0.2, q[2]) if not busy(cf.Position, 26) then return cf end end
		for i = 0, 5 do local cf = at * CFrame.new((i % 2 == 0 and 1 or -1) * (240 + i // 2 * 70), 0.1, 20) if not busy(cf.Position, 26) then return cf end end
		return nil
	end
	-- огромным нужен весь конец полосы: крыло шире неё в четыре раза
	for i = 0, big and 1 or 7 do
		local s = i % 2 == 0 and -1 or 1
		local cf = at * CFrame.new(s * (run[3] / 2 - (big and 100 or 40) - i // 2 * 66), 0.14, run[1]) * CFrame.Angles(0, rad(-s * 90) + math.pi, 0)
		if not busy(cf.Position, big and 120 or 34) then return cf end
	end
	return nil
end
-- стоит ли машина на своей базе или полосе: там чинят и пополняют
function Base.home(m): boolean
	if not Base.On or not Base.At[m.side] then return false end
	local l = Base.At[m.side]:PointToObjectSpace(m.cf.Position)
	return math.abs(l.X) < 200 and l.Z > -150 and l.Z < 122 or m.c.air and math.abs(l.X) < 640 and l.Z > 100 and l.Z < 180
end
function Base.safe(p: Vector3): boolean
	for _, at in Base.At do local l = at:PointToObjectSpace(p) if math.abs(l.X) < 215 and l.Z > -165 and l.Z < 122 then return true end end
	return false
end
function Base.spot(side: string, kind: string?, big: boolean?): CFrame?
	if not Base.On then return nil end
	if kind == "plane" or kind == "heli" then return air(side, kind, big == true) end
	for _, q in Plan.spots do
		local cf = Base.At[side] * CFrame.new(q[1], 0, q[2]) * CFrame.Angles(0, rad(q[3]), 0)
		if not busy(cf.Position, 18) then return cf end
	end
	return nil
end
local function join(p: Player)
	if not p:GetAttribute("Side") and not Base.hall then
		local n = { red = 0, blue = 0 }
		for _, o in Players:GetPlayers() do local s = o:GetAttribute("Side") if s then n[s] += 1 end end
		p:SetAttribute("Side", n.blue < n.red and "blue" or "red")
	end
	local function add(c: Model)
		if Base.hall and not p:GetAttribute("Side") then Base.hall(p, c) return end -- сторона не выбрана: в начальную комнату (Lobby)
		c:SetAttribute("Side", Base.side(p))
		if not Base.On then return end
		local r = c:WaitForChild("HumanoidRootPart", 5)
		task.wait()
		if r and c.Parent and not c:GetAttribute("Hangar") and not c:GetAttribute("In") then c:PivotTo(Base.point(Base.side(p))) end
	end
	p.CharacterAdded:Connect(add)
	if p.Character then task.spawn(add, p.Character) end
end

-- ---------- техника команды: стоит у круга, сгоревшая или угнанная возвращается ----------
local function garage(side: string)
	for _, q in Plan.cars do
		local cf = Base.At[side] * CFrame.new(q[2], 0, q[3]) * CFrame.Angles(0, rad(q[4]), 0)
		task.spawn(function()
			local id, away = Machine.spawn(q[1], cf, side), 0
			while task.wait(5) do
				local m = id and Machine.All[id]
				local lone = m and not next(m.seats)
				if m and not m.dead and (not lone or (m.cf.Position - cf.Position).Magnitude < 60) then away = 0 continue end
				away += 5
				if away < (m and not m.dead and 120 or 40) or busy(cf.Position, 14) then continue end
				if m and lone then Machine.remove(id) end
				id, away = Machine.spawn(q[1], cf, side), 0
			end
		end)
	end
end

function Base.start()
	local art = RS:FindFirstChild("BaseArt")
	Base.On = art ~= nil and not RS:GetAttribute("Street")
	if Base.On then
		local home = Instance.new("Folder") home.Name = "База"
		local hard = Instance.new("Folder") hard.Name = "Твёрдое" hard.Parent = home
		for _, s in SIDES do Base.At[s] = place(s) build(s, art :: Instance, home, hard) end
		home.Parent = workspace
		Machine.home = Base.home
		if Machine.nuke then Machine.nuke.safe = Base.safe end
		-- проверочная земля маленькая: добавляем поле вокруг, чтобы самолётам было где летать. У своей карты друга это не нужно
		local g = workspace:FindFirstChild("Земля")
		if g and g:IsA("BasePart") and not Map.Base then
			local a = g.Size.X / 2
			for _, q in { { -1, 0 }, { 1, 0 }, { 0, -1 }, { 0, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 }, { 1, 1 } } do
				local p = part(home, CFrame.new(q[1] * (a + 1024), g.Position.Y, q[2] * (a + 1024)), V(q[1] == 0 and a * 2 or 2048, g.Size.Y, q[2] == 0 and a * 2 or 2048), g.Color, g.Material, true)
				p.Name = "Поле"
			end
		end
		for _, s in SIDES do garage(s) end
	end
	Players.PlayerAdded:Connect(join)
	for _, p in Players:GetPlayers() do task.spawn(join, p) end
end
return Base
