-- Только в Studio: три бойца-мишени для проверки оружия и команда выдать костюм или рану.
local RS = game:GetService("ReplicatedStorage")
local Dev = { order = 95 }
function Dev.start()
	if not game:GetService("RunService"):IsStudio() then return end
	local Gun, Health, Suit = require(script.Parent.Gun), require(script.Parent.GunHealth), require(script.Parent.GunSuit)
	local function dummy(i, at)
		local m = Suit.body()
		m.Name = "Мишень " .. i
		m:PivotTo(at) m.Parent = workspace
		Health.join(m) Gun.join(m)
		Suit.wear(m, ({ "army:pesok", "marine:noch", "jugg:olive" })[i])
		m.Humanoid.Died:Once(function() task.wait(5) m:Destroy() dummy(i, at) end)
		return m
	end
	-- мишени стоят у круга Красных и только с признаком Parade
	if RS:GetAttribute("Parade") then
		local at = require(script.Parent.Base).At.red
		for i = 1, 3 do dummy(i, (at or CFrame.new()) * CFrame.new(-14 + i * 7, 3.2, 120) * CFrame.Angles(0, math.pi, 0)) end
	end
	local b = Instance.new("BindableFunction") b.Name = "GunDev" b.Parent = game.ServerStorage
	b.OnInvoke = function(cmd, m, x, y) if cmd == "take" then Gun.take(m, x) elseif cmd == "dummy" then return dummy(m, x) elseif cmd == "man" then return Gun.man(m, x, y[1], y[2], y[3], m:FindFirstChild(require(RS.Shared.Guns).Wrap[x]), m.HumanoidRootPart.Position, Vector3.new(0, 0, 1)) elseif cmd == "suit" then Suit.wear(m, x) elseif cmd == "lose" then return Health.lose(m, x, y) elseif cmd == "hurt" then return Health.hurt(m, x, y) elseif cmd == "state" then local s = Gun.S[m] return s and { gun = s.gun, ammo = s.ammo, spare = s.spare, count = s.count } end return nil end
end
return Dev
