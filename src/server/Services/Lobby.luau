-- Начальная комната: игрок появляется здесь и сам выбирает сторону, встав в красное или синее кольцо. Зал рисует клиент (MenuHall), тут твёрдый пол и проверка мест.
-- Признак бойца Hall: он в комнате, ранить его нельзя и сам он не стреляет. В Studio комнату отключает признак NoHangar.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Hall = require(RS.Shared.HallPlan)
local Base = require(script.Parent.Base)
local Shop = require(script.Parent.Shop)
local Cat = require(RS.Shared.Catalog)
local Lobby = { order = 63, shut = nil :: any }
local V, CF = Vector3.new, CFrame.new
local ev: RemoteEvent
Lobby.On = RS:FindFirstChild("HallArt") ~= nil and not RS:GetAttribute("NoHangar")

local function root(c: Model?): (BasePart?, Humanoid?)
	local h = c and c:FindFirstChildOfClass("Humanoid")
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if h and h.Health > 0 and r then return r :: BasePart, h end
	return nil, nil
end
function Lobby.count(side: string): number
	local n = 0
	for _, p in Players:GetPlayers() do if p:GetAttribute("Side") == side then n += 1 end end
	return n
end
-- поставить бойца в комнату
function Lobby.put(p: Player, c: Model)
	local r = c:WaitForChild("HumanoidRootPart", 5) :: BasePart?
	c:SetAttribute("Hall", true) c:SetAttribute("Side", nil)
	task.wait() -- в первый миг боец ещё не стоит в мире
	if not r then return end
	if not c.Parent or c:GetAttribute("Hangar") then return end
	local s = Hall.spawn
	c:PivotTo(CF(Hall.at + V(s[1] + (math.random() * 2 - 1) * s[3], 3.1, s[2] + (math.random() * 2 - 1) * s[4])))
	r.Anchored = false
end
-- можно ли встать на сторону: мест не больше 25 и не намного больше, чем у врага
function Lobby.room(side: string): string
	local a, b = Lobby.count(side), Lobby.count(side == "red" and "blue" or "red")
	if a >= Hall.max then return "full" end
	if a > b + 1 and not Run:IsStudio() then return "many" end
	return "ok"
end
function Lobby.join(p: Player, side: any): string
	local c = p.Character
	local r = root(c)
	if (side ~= "red" and side ~= "blue") or not c or not r or not c:GetAttribute("Hall") or c:GetAttribute("Hangar") then return "no" end
	local q = Hall.rings[side]
	if (V(r.Position.X, 0, r.Position.Z) - V(Hall.at.X + q[1], 0, Hall.at.Z + q[2])).Magnitude > q[3] + 5 then return "no" end
	local can = Lobby.room(side)
	if can ~= "ok" then return can end
	if Lobby.shut and Lobby.shut() then return "shut" end -- бой только что кончился
	p:SetAttribute("Side", side)
	c:SetAttribute("Side", side) c:SetAttribute("Hall", nil)
	c:PivotTo(Base.point(side))
	-- выбранная в ангаре машина ждёт на стоянке
	local ride = p:GetAttribute("ride")
	if ride and Shop.go then task.delay(0.4, function() if p.Character == c and root(c) then Shop.go(p, ride) end end) end
	return "ok"
end
-- из боя обратно в комнату: только целым и не в машине
function Lobby.out(p: Player): string
	local c = p.Character
	local r, h = root(c)
	if not c or not r or not h or c:GetAttribute("In") or c:GetAttribute("Hall") then return "no" end
	if h.Health < h.MaxHealth and not Run:IsStudio() then return "hurt" end
	p:SetAttribute("Side", nil)
	c:SetAttribute("Hangar", nil)
	Lobby.put(p, c)
	return "ok"
end
if Lobby.On then Base.hall = Lobby.put end

function Lobby.start()
	ev = Instance.new("RemoteEvent") ev.Name = "Hall" ev.Parent = RS
	if not Lobby.On then return end
	local f = Instance.new("Folder") f.Name = "Начальная комната"
	for _, q in Hall.solid do
		local p = Instance.new("Part") p.Anchored, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, 1
		p.Size, p.CFrame, p.Material = V(q[4], q[5], q[6]), CF(Hall.at + V(q[1], q[2], q[3])) * CFrame.Angles(0, math.rad(q[7] or 0), 0), Enum.Material.Concrete p.Parent = f
	end
	f.Parent = workspace
	Shop.ride = function(p: Player, id: any)
		if id ~= nil and not (type(id) == "string" and Cat.By[id] and Shop.owns(p, id)) then return end
		p:SetAttribute("ride", id)
	end
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(p) last[p] = nil end)
	ev.OnServerEvent:Connect(function(p, what, side)
		if os.clock() - (last[p] or 0) < 0.3 then return end
		last[p] = os.clock()
		local r = what == "join" and Lobby.join(p, side) or what == "out" and Lobby.out(p) or "no"
		ev:FireClient(p, what, r)
	end)
end
return Lobby
