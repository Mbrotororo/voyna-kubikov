-- Базы Красных и Синих на карте друга (Map.Bases): места бойцов, стоянки, полоса, площадки вертолётов, дежурная техника, стороны игроков.
-- Штаб, ангары, стены и полосу ставит карта. Отсюда только разметка: круг стороны, флаги, круги вертолётов.
-- Оси базы Base.At[сторона]: начало в середине базы, -Z к середине карты, X вправо. Base.point(сторона) место бойца, Base.spot(сторона) свободная стоянка, Base.side(игрок) сторона.
-- Без баз (атрибут Street у ReplicatedStorage) все появляются в Map.Spawn.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Map = require(RS.Shared.Map) :: any
local Ground = require(RS.Shared.Ground)
local Plan = require(RS.Shared.BasePlan) :: any
local Cat = require(RS.Shared.Catalog)
local Machine = require(script.Parent.Machine)
local World = require(script.Parent.World) :: any
local Base = { order = 62, On = false, At = {} :: { [string]: CFrame } }
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local TINT = { red = Color3.fromRGB(176, 44, 34), blue = Color3.fromRGB(34, 84, 164) }
local WHITE, ASPH, RIM = Color3.fromRGB(214, 212, 204), Color3.fromRGB(74, 75, 77), Color3.fromRGB(150, 148, 142)
local SIDES = { "red", "blue" }
-- места в осях базы: x вправо, z назад от середины карты
local PADS = {} for _, z in { -78, 20 } do for i = 1, 3 do for _, s in { -1, 1 } do table.insert(PADS, { s * (i * 80 - 22), z }) end end end
local CARS = { { "btr80", -30, -330 }, { "btr80", 30, -330 }, { "m1151", -54, -330 }, { "m1151", 54, -330 },
	{ "zu23", -190, -340 }, { "zu23", 190, -340 } } -- две бесплатные зенитки у переднего края базы, садится любой боец стороны
Base.SPAWN = { 0, 0, 34 } -- круг появления: середина и радиус, считается по Map.Bases.spawns

local function part(home: Instance, cf: CFrame, size: Vector3, color: Color3, mat: Enum.Material): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Size, p.CFrame, p.Color, p.Material = size, cf, color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = home
	return p
end
local function build(side: string, art: Instance?, home: Folder)
	local at = Base.At[side]
	local f = Instance.new("Folder") f.Name = side f.Parent = home
	-- круги: лежачие цилиндры, каждый следующий чуть выше. UP: рельеф на площадке чуть бугрится, краска лежит над ним
	local UP = 0.4
	local function disc(x: number, z: number, r: number, top: number, color: Color3, mat: Enum.Material?)
		local p = part(f, at * CF(x, UP + top - 0.7, z) * CFrame.Angles(0, 0, rad(90)), V(1.4, r * 2, r * 2), color, mat or Enum.Material.Asphalt)
		p.Shape = Enum.PartType.Cylinder
	end
	local x, z, r = Base.SPAWN[1], Base.SPAWN[2], Base.SPAWN[3]
	disc(x, z, r + 1.6, 0.12, RIM, Enum.Material.Concrete) disc(x, z, r, 0.26, ASPH) disc(x, z, r - 1, 0.28, TINT[side]) disc(x, z, r - 5, 0.3, ASPH) disc(x, z, r / 2 + 1, 0.32, WHITE) disc(x, z, r / 2, 0.34, ASPH)
	for _, q in PADS do
		disc(q[1], q[2], 31.6, 0.12, RIM, Enum.Material.Concrete) disc(q[1], q[2], 30, 0.26, ASPH) disc(q[1], q[2], 28, 0.28, WHITE) disc(q[1], q[2], 26, 0.3, ASPH)
		for _, d in { -5, 5 } do part(f, at * CF(q[1] + d, UP + 0.28, q[2]), V(2, 0.12, 16), WHITE, Enum.Material.Asphalt) end
		part(f, at * CF(q[1], UP + 0.28, q[2]), V(8, 0.12, 2), WHITE, Enum.Material.Asphalt)
	end
	if not art then return end
	for _, q in { { x - r - 5, z }, { x + r + 5, z } } do
		local cf = at * CF(q[1], 0, q[2])
		for _, n in { "pole", "flag" } do
			local src = art:FindFirstChild(n)
			if not src then continue end
			local a = Plan.art[n]
			local m = src:Clone()
			m.CFrame = cf * CF(a[3], a[4], a[5])
			if n == "flag" then m.Transparency = 1 m:SetAttribute("At", cf) m:SetAttribute("Side", side) m:AddTag("Flag") end
			m.Parent = f
		end
	end
end

-- ---------- стороны и появление ----------
function Base.side(p: Player): string return p:GetAttribute("Side") or "red" end
function Base.point(side: string): CFrame
	if not Base.On then return CF(Map.Spawn + V(math.random(-9, 9), 1, math.random(-5, 5))) end
	local s = Base.SPAWN
	local a, r = math.random() * math.pi * 2, math.sqrt(math.random()) * (s[3] - 6)
	local cf = Base.At[side] * CF(s[1] + math.cos(a) * r, 4, s[2] + math.sin(a) * r)
	return cf + V(0, Ground.height(cf.X, cf.Z) + 4 - cf.Y, 0) -- на месте круга может быть воронка
end
-- воронка от ядерной съела часть разметки: прячем её, а когда засыпали, возвращаем
local hid: { [Instance]: Instance } = {}
function Base.dug(x: number, z: number, r: number, on: boolean)
	local home = workspace:FindFirstChild("База")
	if on and home then for _, p in home:GetDescendants() do if p:IsA("BasePart") and (p.Position - V(x, p.Position.Y, z)).Magnitude < r * 1.05 then hid[p] = p.Parent :: Instance end end for p in hid do p.Parent = nil end
	elseif not on then for p, f in hid do if (p :: BasePart).Position and ((p :: BasePart).Position - V(x, (p :: BasePart).Position.Y, z)).Magnitude < r * 1.05 then p.Parent = f hid[p] = nil end end end
end
function Base.heal() for p, f in hid do p.Parent = f hid[p] = nil end end -- новый бой: разметка снова на месте
-- можно ли здесь воронку от обычного взрыва. Полоса, стоянки, площадки и круг бойцов бетонные: иначе с базы не взлететь и не выехать.
-- Последние двести воронок держим про запас для ядерных, и дважды в одно место яма не нужна
function Base.may(x: number, z: number, r: number, d: number): boolean
	if #Ground.Holes > Ground.MAXHOLES - 200 or Ground.pit(x, z) < -d * 0.5 then return false end
	if not Base.On then return true end
	for _, side in SIDES do
		local b = Map.Bases[side]
		if math.abs(x - b.at.X) > 700 or math.abs(z - b.at.Z) > 1500 then continue end
		local lane = b.runway
		if math.abs(x - lane.from.X) < r + 75 and z > math.min(lane.from.Z, lane.to.Z) - r and z < math.max(lane.from.Z, lane.to.Z) + r then return false end
		local l = Base.At[side]:PointToObjectSpace(V(x, b.at.Y, z))
		local function near(px: number, pz: number, k: number): boolean return (l.X - px) ^ 2 + (l.Z - pz) ^ 2 < (r + k) ^ 2 end
		if near(Base.SPAWN[1], Base.SPAWN[2], Base.SPAWN[3] + 4) then return false end
		for _, q in PADS do if near(q[1], q[2], 34) then return false end end
		for _, q in CARS do if near(q[2], q[3], 20) then return false end end
		for _, p in b.stalls do local s = Base.At[side]:PointToObjectSpace(p) for _, o in { 0, -38, 38 } do if near(s.X, s.Z + o, 20) then return false end end end
	end
	return true
end
local function busy(at: Vector3, r: number): boolean
	if Ground.pit(at.X, at.Z) < -1.2 then return true end -- воронка
	for _, m in Machine.All do if (m.cf.Position - at).Magnitude < r + (m.c.big and 70 or 0) then return true end end
	for _, p in Players:GetPlayers() do
		local c = p.Character
		local h = c and c:FindFirstChild("HumanoidRootPart")
		if h and (h.Position - at).Magnitude < 9 then return true end
	end
	return false
end
-- самолёты встают в начале полосы, передние заняты первыми: взлетают все в одну сторону и никого не задевают. Вертолёты на площадках
local function air(side: string, kind: string, big: boolean): CFrame?
	if kind == "heli" then
		for _, q in PADS do local cf = Base.At[side] * CF(q[1], 0.7, q[2]) if not busy(cf.Position, 26) then return cf end end
		return nil
	end
	local run = Map.Bases[side].runway
	local dir = (run.to - run.from).Unit
	local face = CFrame.lookAlong(run.from + V(0, 0.22, 0), dir)
	for i = 0, big and 2 or 11 do
		local cf = big and face * CF(0, 0, -(520 - i * 205)) or face * CF(i % 2 == 0 and -32 or 32, 0, -(500 - i // 2 * 84))
		if not busy(cf.Position, big and 110 or 34) then return cf end
	end
	return nil
end
-- стоит ли машина на своей базе или полосе: там чинят и пополняют
function Base.home(m): boolean
	if not Base.On or not Base.At[m.side] then return false end
	local l = Base.At[m.side]:PointToObjectSpace(m.cf.Position)
	return l.Z > -400 and l.Z < 270 and math.abs(l.X) < (m.c.air and 1330 or 420) and l.Y < 60
end
-- игрок у себя на базе или в зале: только там работает магазин
function Base.here(p: Player): boolean
	local c = p.Character
	local r = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not Base.On or c and c:GetAttribute("Hall") then return true end
	local b = Map.Bases[Base.side(p)]
	if not r or not b then return false end
	local d = r.Position - b.at
	return math.abs(d.X) < 440 and math.abs(d.Z) < 450
end
function Base.spot(side: string, kind: string?, big: boolean?): CFrame?
	if not Base.On then return nil end
	if kind == "plane" or kind == "heli" then return air(side, kind, big == true) end
	local at = Base.At[side]
	for row = 0, 2 do -- десять стоянок карты, за ними ещё два ряда
		for _, p in Map.Bases[side].stalls do
			local l = at:PointToObjectSpace(p)
			local cf = at * CF(l.X, 0, l.Z + ({ 0, -38, 38 })[row + 1])
			if not busy(cf.Position, 18) then return cf end
		end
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

-- ---------- техника команды: стоит у выезда, сгоревшая или угнанная возвращается ----------
local function garage(side: string)
	for _, q in CARS do
		if not Cat.By[q[1]] then continue end
		local cf = Base.At[side] * CF(q[2], 0, q[3])
		cf += V(0, Ground.height(cf.X, cf.Z) - cf.Y, 0)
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
	workspace:SetAttribute("Half", (Ground :: any).HALF) -- край карты: MachineEdge, MachineFly
	Base.On = Map.Bases ~= nil and Map.Bases.red ~= nil and not RS:GetAttribute("Street")
	World.may = Base.may
	if Base.On then
		local home = Instance.new("Folder") home.Name = "База"
		for _, s in SIDES do
			local b = Map.Bases[s]
			Base.At[s] = CFrame.lookAlong(b.at, V(b.at.X < 0 and 1 or -1, 0, 0))
			local mid = Vector3.zero
			for _, p in b.spawns do mid += p / #b.spawns end
			local l = Base.At[s]:PointToObjectSpace(mid)
			if s == "red" then Base.SPAWN = { 0, l.Z, 34 } end
		end
		for _, s in SIDES do build(s, RS:FindFirstChild("BaseArt"), home) end
		home.Parent = workspace
		Machine.home = Base.home
		if Machine.nuke then Machine.nuke.dug = Base.dug end
		for _, s in SIDES do garage(s) end
	end
	Players.PlayerAdded:Connect(join)
	for _, p in Players:GetPlayers() do task.spawn(join, p) end
end
return Base
