-- Раны по частям тела: кровотечение, хромота, бинт, аптечка. Состояние лежит в атрибутах бойца, его видят все.
-- w_lleg = 1 рана кровоточит, 2 перевязана, 3 оторвана, у головы 4 расплющена. Работает для игроков и для ботов: Health.join(модель).
-- У всех 100 хп. Оторванное бинтом не лечится: боец истекает кровью, целым станет после возрождения.
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Guns = require(RS.Shared.Guns)
local Health = { order = 20, BLEED = 0.6, LOST = 4, TEAR = 60 } -- BLEED: хп в секунду от одной раны, LOST: от оторванного, TEAR: сколько урона выдержит рука или нога
local LIMBS = { "head", "body", "larm", "rarm", "lleg", "rleg" }
Health.LIMBS = LIMBS

local taken: { [Model]: { [string]: number } } = {}

function Health.join(m: Model)
	for _, l in LIMBS do m:SetAttribute("w_" .. l, 0) end
	taken[m] = {}
	m.Destroying:Once(function() taken[m] = nil Health.way[m] = nil end)
	local h = m:FindFirstChildOfClass("Humanoid") or m:WaitForChild("Humanoid", 5)
	if h then
		h.MaxHealth = 100 h.Health = 100
		-- тело не рассыпается: падает и лежит до возрождения (как именно, решает Health.fallen, рисует GunDeath)
		h.BreakJointsOnDeath = false h.RequiresNeck = false
		h.Died:Once(function() Health.fallen(m) end)
	end
	CS:AddTag(m, "Man")
end
-- куда упал: 1 на колени и вперёд, 2 на спину, 3 набок, 4 остался сидеть на коленях, 5 и 6 отбросило взрывом вперёд или назад
Health.way = {} :: { [Model]: any } -- последний удар: { направление, взрыв }
function Health.fallen(m: Model)
	local r = m:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not r then return end
	for _, p in m:GetChildren() do if p:IsA("BasePart") then p.Anchored = true p.CanCollide = false end end -- позу лежащему телу даёт GunDeath
	local w = Health.way[m] Health.way[m] = nil
	local dir = w and w[1]
	local back = not dir or r.CFrame.LookVector:Dot(dir) < 0.15 -- попали спереди: падает назад или оседает
	local legs = (m:GetAttribute("w_lleg") or 0) >= 3 or (m:GetAttribute("w_rleg") or 0) >= 3
	local list = w and w[2] and (back and { 6 } or { 5 }) or legs and { 3, 2 } or back and { 1, 2, 2, 3, 4 } or { 1, 1, 3, 4 }
	m:SetAttribute("Die", m:GetAttribute("Die") or list[math.random(#list)])
end
-- урон в часть тела; возвращает нанесённое и убит ли
function Health.hurt(m: Model, limb: string, dmg: number, by: any?): (number, boolean)
	local h = m:FindFirstChildOfClass("Humanoid")
	if not h or h.Health <= 0 or m:GetAttribute("Hall") or workspace:GetAttribute("Hold") then return 0, false end
	h.Health = math.max(0, h.Health - dmg)
	local was = limb ~= "none" and m:GetAttribute("w_" .. limb) or 0
	if was < 3 and limb ~= "none" then
		if dmg >= 8 then m:SetAttribute("w_" .. limb, 1) end
		local t = taken[m]
		if t and limb ~= "body" and limb ~= "none" then
			t[limb] = (t[limb] or 0) + dmg
			if t[limb] >= (limb == "head" and 95 or Health.TEAR) then Health.lose(m, limb) end
		end
	end
	if by then m:SetAttribute("by", by) end
	return dmg, h.Health <= 0
end
-- оторвать руку, ногу или голову. flat: голову расплющило молотом
function Health.lose(m: Model, limb: string, flat: boolean?)
	if limb == "body" or limb == "none" or (m:GetAttribute("w_" .. limb) or 0) >= 3 then return end
	m:SetAttribute("w_" .. limb, flat and 4 or 3)
	local h = m:FindFirstChildOfClass("Humanoid")
	if limb == "head" and h then h.Health = 0 end
	if Health.onLose then Health.onLose(m, limb) end
end
function Health.lost(m: Model, limb: string): boolean return (m:GetAttribute("w_" .. limb) or 0) >= 3 end
-- может ли держать оружие
function Health.armed(m: Model): boolean return not Health.lost(m, "larm") and not Health.lost(m, "rarm") end
-- какую рану лечить первой: ноги, руки, потом остальное
function Health.worst(m: Model): string?
	for _, l in { "lleg", "rleg", "body", "head", "rarm", "larm" } do if m:GetAttribute("w_" .. l) == 1 then return l end end
	return nil
end
function Health.bandage(m: Model, limb: string?): boolean
	local l = limb and m:GetAttribute("w_" .. limb) == 1 and limb or Health.worst(m)
	if not l then return false end
	m:SetAttribute("w_" .. l, 2)
	return true
end
function Health.medkit(m: Model)
	local h = m:FindFirstChildOfClass("Humanoid")
	if h and h.Health > 0 then h.Health = math.min(h.MaxHealth, h.Health + 70) end
end

function Health.fell(m: Model, d: number)
	local dead = d > 22.5
	if Health.mark then Health.mark(m, nil, "fall") end
	Health.hurt(m, "none", dead and 999 or 80)
	for _, l in { "lleg", "rleg" } do if (m:GetAttribute("w_" .. l) or 0) < 3 then m:SetAttribute("w_" .. l, 1) end end
	if Health.onFall then Health.onFall(m, dead) end
end

function Health.start()
	-- здоровье само не растёт: лечит только аптечка
	local off = Instance.new("Script") off.Name = "Health" off.Parent = game.StarterPlayer.StarterCharacterScripts
	local function add(p: Player)
		p.CharacterAdded:Connect(Health.join)
		if p.Character then Health.join(p.Character) end
	end
	game.Players.PlayerAdded:Connect(add)
	for _, p in game.Players:GetPlayers() do add(p) end
	-- падения: со второго этажа ломаются ноги и минус 80 хп, с третьего смерть. Силовая броня держит удар
	local fall: { [Model]: any } = {}
	task.spawn(function()
		while true do
			task.wait(0.07)
			for _, m in CS:GetTagged("Man") do
				local r, h = m:FindFirstChild("HumanoidRootPart"), m:FindFirstChildOfClass("Humanoid")
				if not r or not h or h.Health <= 0 then fall[m] = nil continue end
				local f = fall[m]
				local y, vy = r.Position.Y, r.AssemblyLinearVelocity.Y
				if m:GetAttribute("In") or m:GetAttribute("Chute") or r.Anchored or not f or math.abs(y - f.y) > 14 + math.abs(vy) * 0.2 then fall[m] = { y = y, top = y, down = false, hold = os.clock() + 0.25 } continue end
				f.y = y
				if vy < -14 then f.down = true f.top = math.max(f.top, y)
				elseif f.down and vy > -5 then
					local d = f.top - y
					f.down = false f.top = y
					if os.clock() > f.hold and d > 9 and m:GetAttribute("Armor") ~= "power" then Health.fell(m, d) end
				elseif not f.down then f.top = vy > 3 and math.max(f.top, y) or y end
			end
		end
	end)
	task.spawn(function()
		while true do
			task.wait(1)
			for _, m in CS:GetTagged("Man") do
				local h = m:FindFirstChildOfClass("Humanoid")
				if not h or h.Health <= 0 then continue end
				local n, gone = 0, 0
				for _, l in LIMBS do local w = m:GetAttribute("w_" .. l) if w == 1 then n += 1 elseif w and w >= 3 then gone += 1 end end
				if n + gone > 0 then h.Health = math.max(0, h.Health - Health.BLEED * math.min(n, 3) - Health.LOST * math.min(gone, 2)) end
			end
		end
	end)
end
return Health
