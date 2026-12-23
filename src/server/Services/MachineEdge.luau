-- Край карты (решение 1DEX1): за краем авиации даётся 10 секунд, танкам и машинам 15, пехоте 30. Не вернулся: техника взрывается, боец погибает.
-- Половина карты в стадах: атрибут Half у workspace.
local Players = game:GetService("Players")
local Machine = require(script.Parent.Machine)
local Health = require(script.Parent.GunHealth)
local Edge = { order = 64, HALF = 2600, AIR = 10, CAR = 15, MAN = 30 }

function Edge.out(p: Vector3): boolean
	local h = workspace:GetAttribute("Half") or Edge.HALF
	return math.abs(p.X) > h or math.abs(p.Z) > h
end
function Edge.start()
	local since: { [Player]: number } = {}
	local Gun = (require :: any)(script.Parent.Gun)
	Players.PlayerRemoving:Connect(function(p) since[p] = nil end)
	task.spawn(function()
		while task.wait(0.5) do
			for _, p in Players:GetPlayers() do
				local ch = p.Character
				local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
				local hum = ch and ch:FindFirstChildOfClass("Humanoid")
				local m = ch and Machine.All[ch:GetAttribute("In") or -1]
				local free = not ch or not root or not hum or hum.Health <= 0 or not p:GetAttribute("Side") or ch:GetAttribute("Hall") or ch:GetAttribute("Hangar") or m and m.dead
				if free or not Edge.out(m and m.cf.Position or (root :: BasePart).Position) then
					if since[p] then since[p] = nil p:SetAttribute("Edge", nil) end
					continue
				end
				local t = os.clock()
				since[p] = since[p] or t
				local left = math.ceil((not m and Edge.MAN or m.c.air and Edge.AIR or Edge.CAR) - (t - since[p]))
				p:SetAttribute("Edge", math.max(left, 0))
				if left <= 0 then
					since[p] = nil p:SetAttribute("Edge", nil)
					if m then
						local at = m.cf.Position
						Machine.kill(m, "ammo")
						if m.c.air then Gun.boom(at, 10, 200, true, nil) end
					else Health.hurt(ch :: Model, "body", 999) end
				end
			end
		end
	end)
end
return Edge
