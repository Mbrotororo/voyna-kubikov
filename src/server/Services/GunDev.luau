-- Только в Studio: три бойца-мишени для проверки оружия и команда выдать костюм или рану.
local RS = game:GetService("ReplicatedStorage")
local Dev = { order = 95 }
function Dev.start()
	if not game:GetService("RunService"):IsStudio() then return end
	local Gun, Health = require(script.Parent.Gun), require(script.Parent.GunHealth)
	local function dummy(i, at)
		local d = Instance.new("HumanoidDescription")
		local c = Color3.fromRGB(234, 184, 146)
		d.HeadColor, d.TorsoColor, d.LeftArmColor, d.RightArmColor, d.LeftLegColor, d.RightLegColor = c, Color3.fromRGB(88, 96, 66), Color3.fromRGB(88, 96, 66), Color3.fromRGB(88, 96, 66), Color3.fromRGB(70, 74, 54), Color3.fromRGB(70, 74, 54)
		local m = game.Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
		m.Name = "Мишень " .. i
		m.Humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		m:PivotTo(at) m.Parent = workspace
		Health.join(m) Gun.join(m)
		m.Humanoid.Died:Once(function() task.wait(5) m:Destroy() dummy(i, at) end)
		return m
	end
	for i = 1, 3 do dummy(i, CFrame.new(-14 + i * 7, 3.2, -22) * CFrame.Angles(0, math.pi, 0)) end
	local b = Instance.new("BindableFunction") b.Name = "GunDev" b.Parent = game.ServerStorage
	b.OnInvoke = function(cmd, m, x, y) if cmd == "take" then Gun.take(m, x) elseif cmd == "man" then return Gun.man(m, x, y[1], y[2], nil, m:FindFirstChild(require(RS.Shared.Guns).Wrap[x]), m.HumanoidRootPart.Position, Vector3.new(0, 0, 1)) elseif cmd == "lose" then return Health.lose(m, x, y) elseif cmd == "hurt" then return Health.hurt(m, x, y) elseif cmd == "state" then local s = Gun.S[m] return s and { gun = s.gun, ammo = s.ammo, spare = s.spare, count = s.count } end return nil end
end
return Dev
