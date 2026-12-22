-- Раны по частям тела: кровотечение, хромота, бинт, аптечка. Состояние лежит в атрибутах бойца, его видят все.
-- w_lleg = 1 рана кровоточит, 2 перевязана. Работает для игроков и для ботов: Health.join(модель).
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Guns = require(RS.Shared.Guns)
local Health = { order = 20, BLEED = 1.1 } -- столько здоровья в секунду отнимает одна рана
local LIMBS = { "head", "body", "larm", "rarm", "lleg", "rleg" }
Health.LIMBS = LIMBS

function Health.join(m: Model)
	for _, l in LIMBS do m:SetAttribute("w_" .. l, 0) end
	CS:AddTag(m, "Man")
end
-- урон в часть тела; возвращает нанесённое и убит ли
function Health.hurt(m: Model, limb: string, dmg: number, by: any?): (number, boolean)
	local h = m:FindFirstChildOfClass("Humanoid")
	if not h or h.Health <= 0 then return 0, false end
	h.Health = math.max(0, h.Health - dmg)
	if dmg >= 8 and limb then m:SetAttribute("w_" .. limb, 1) end
	if by then m:SetAttribute("by", by) end
	return dmg, h.Health <= 0
end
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

function Health.start()
	-- здоровье само не растёт: лечит только аптечка
	local off = Instance.new("Script") off.Name = "Health" off.Parent = game.StarterPlayer.StarterCharacterScripts
	local function add(p: Player)
		p.CharacterAdded:Connect(Health.join)
		if p.Character then Health.join(p.Character) end
	end
	game.Players.PlayerAdded:Connect(add)
	for _, p in game.Players:GetPlayers() do add(p) end
	task.spawn(function()
		while true do
			task.wait(1)
			for _, m in CS:GetTagged("Man") do
				local h = m:FindFirstChildOfClass("Humanoid")
				if not h or h.Health <= 0 then continue end
				local n = 0
				for _, l in LIMBS do if m:GetAttribute("w_" .. l) == 1 then n += 1 end end
				if n > 0 then h.Health = math.max(0, h.Health - Health.BLEED * math.min(n, 3)) end
			end
		end
	end)
end
return Health
