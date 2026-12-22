--!strict
-- Пробные инструменты на сервере: кувалда и пушка. Уйдут, когда появится настоящее оружие.
local RS = game:GetService("ReplicatedStorage")
local World = require(script.Parent.World)
local Tools = { order = 50 }

function Tools.start()
	local use = Instance.new("RemoteEvent") use.Name = "Use" use.Parent = RS
	local shot = Instance.new("RemoteEvent") shot.Name = "Shot" shot.Parent = RS
	local last: { [Player]: number } = {}
	local KIND = { hammer = { r = 1.5, reach = 16, cd = 0.38, burn = false }, cannon = { r = 7, reach = 900, cd = 0.6, burn = true } }

	use.OnServerEvent:Connect(function(plr, kind, pos)
		local k = KIND[kind]
		if not k or typeof(pos) ~= "Vector3" or pos ~= pos then return end
		local root = plr.Character and plr.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or (root.Position - pos).Magnitude > k.reach then return end
		local t = os.clock()
		if t - (last[plr] or 0) < k.cd * 0.9 then return end
		last[plr] = t
		if kind == "cannon" then
			local fly = (root.Position - pos).Magnitude / 420
			shot:FireAllClients(root.Position + Vector3.new(0, 2, 0), pos, fly)
			task.wait(fly)
		end
		World.blast(pos, k.r, k.burn)
	end)
	game.Players.PlayerRemoving:Connect(function(p) last[p] = nil end)
end

return Tools
