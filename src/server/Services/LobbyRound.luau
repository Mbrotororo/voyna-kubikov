-- Ход боя. Кто-то встал в кольцо: пошёл отсчёт, люди собираются на своих базах. Потом бой на время, итог, и все возвращаются в начальную комнату.
-- Пока бой не начался, атрибут Hold у workspace: оружие и моторы молчат, за стены базы не выйти. Что сейчас идёт, видно в атрибутах workspace:
-- Phase "idle" никого, "count" отсчёт, "fight" бой, "end" итог; PhaseAt серверное время конца; Red, Blue счёт; Won кто победил.
-- Режимов пока нет: победа по числу убийств. Другой режим меняет Round.points и Round.stop. В Studio без отсчёта: признак NoRound у ReplicatedStorage.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local CS = game:GetService("CollectionService")
local Lobby = require(script.Parent.Lobby)
local Base = require(script.Parent.Base)
local Machine = require(script.Parent.Machine)
local Score = require(script.Parent.GunScore)
local studio = Run:IsStudio()
local Round = { order = 66, COUNT = studio and 20 or 60, SHORT = 20, FULL = 8, FIGHT = 900, END = 9 }
local V, CF = Vector3.new, CFrame.new
local phase = "idle"
local walls: { BasePart } = {}
local points = { red = 0, blue = 0 }

local function now(): number return workspace:GetServerTimeNow() end
local function set(p: string, sec: number?)
	phase = p
	workspace:SetAttribute("PhaseAt", sec and now() + sec or nil)
	workspace:SetAttribute("Phase", p)
	local hold = p == "count" or p == "end"
	workspace:SetAttribute("Hold", hold or nil)
	for _, w in walls do w.CanCollide = hold end
end
local function left(): number return (workspace:GetAttribute("PhaseAt") or 0) - now() end
function Round.points(side: string, n: number)
	if phase ~= "fight" or points[side] == nil then return end
	points[side] += n
	workspace:SetAttribute(side == "red" and "Red" or "Blue", points[side])
end
-- закончить бой сейчас: won "red", "blue" или nil, если ничья
function Round.stop(won: string?)
	if phase ~= "fight" then return end
	for _, p in Players:GetPlayers() do if won and p:GetAttribute("Side") == won then Score.win(p) end end
	workspace:SetAttribute("Won", won or "none")
	set("end", Round.END)
end
local function clear()
	-- техника уезжает; дежурные машины базы ставят заново сами
	for id, m in Machine.All do Machine.empty(m) Machine.remove(id) end
	for _, p in Players:GetPlayers() do
		if not p:GetAttribute("Side") then continue end
		p:SetAttribute("Side", nil)
		local c = p.Character
		local h = c and c:FindFirstChildOfClass("Humanoid")
		if not c or not h or h.Health <= 0 then continue end -- погибший появится уже в комнате
		for _, l in { "head", "body", "larm", "rarm", "lleg", "rleg" } do if c:GetAttribute("w_" .. l) then p:LoadCharacter() c = nil break end end -- раненый выходит целым
		if c then h.Health = h.MaxHealth if c:GetAttribute("Hangar") then c:SetAttribute("Hall", true) c:SetAttribute("Side", nil) else task.spawn(Lobby.put, p, c) end end
	end
	points.red, points.blue = 0, 0
	workspace:SetAttribute("Red", 0) workspace:SetAttribute("Blue", 0) workspace:SetAttribute("Won", nil)
	-- карту в целый вид возвращает напарник: World.reset
	local World = require(script.Parent.World) :: any
	if World.reset then task.spawn(World.reset) end
end
-- стены вокруг базы и полосы на время сбора: людей держат, пули и камера их не видят
local function fence()
	local f = Instance.new("Folder") f.Name = "Сбор" f.Parent = workspace
	for _, at in Base.At do
		for _, q in { { 0, -412, 860, 3 }, { 0, 262, 860, 3 }, { -430, -75, 3, 676 }, { 430, -75, 3, 676 } } do
			local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, false, 1
			p.Size, p.CFrame = V(q[3], 90, q[4]), at * CF(q[1], 44, q[2]) p.Parent = f
			table.insert(walls, p)
		end
	end
end
function Round.start()
	workspace:SetAttribute("Red", 0) workspace:SetAttribute("Blue", 0)
	if not Lobby.On then return end
	fence()
	set("idle")
	Lobby.shut = function() return phase == "end" end
	-- убитый враг: очко стороне
	local function man(m: Instance)
		local h = m:FindFirstChildOfClass("Humanoid") or m:WaitForChild("Humanoid", 5) :: Humanoid?
		if h then (h :: Humanoid).Died:Once(function() local s = m:GetAttribute("Side") if s == "red" then Round.points("blue", 1) elseif s == "blue" then Round.points("red", 1) end end) end
	end
	for _, m in CS:GetTagged("Man") do task.spawn(man, m) end
	CS:GetInstanceAddedSignal("Man"):Connect(man)
	task.spawn(function()
		while true do
			task.wait(0.25)
			local r, b = Lobby.count("red"), Lobby.count("blue")
			local n = r + b
			if RS:GetAttribute("NoRound") then if phase ~= "fight" then set("fight", 86400) end continue end
			if phase == "idle" then
				if n > 0 then set("count", Round.COUNT) end
			elseif phase == "count" then
				if n == 0 then set("idle") continue end
				-- больше половины всех на сервере уже выбрали сторону и есть обе: ждать нечего
				local all = #Players:GetPlayers()
				if n >= all and r > 0 and b > 0 and left() > Round.SHORT then set("count", Round.SHORT) end
				if n >= 50 and left() > Round.FULL then set("count", Round.FULL) end
				if left() <= 0 then Score.round() set("fight", Round.FIGHT) end
			elseif phase == "fight" then
				if n == 0 then clear() set("idle") continue end
				if left() <= 0 then Round.stop(points.red > points.blue and "red" or points.blue > points.red and "blue" or nil) end
			elseif phase == "end" then
				if left() <= 0 then clear() set("idle") end
			end
		end
	end)
end
return Round
