-- Тепловизор в прицеле любой техники (клавиша N): мир серый, моторы и люди светятся. Сквозь стены ничего не видно.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local Run = game:GetService("RunService")
local me = Players.LocalPlayer
local Heat = { order = 64, on = false, live = false }
local FAR, MANY = 5400, 24 -- стады и сколько целей подсвечивать сразу

function Heat.toggle() Heat.on = not Heat.on end
function Heat.start()
	local D, MW = require(script.Parent.MachineDrive), require(script.Parent.MachineWorld)
	local cc = Instance.new("ColorCorrectionEffect") cc.Name = "Тепловизор" cc.Saturation = -1 cc.Contrast = 0.22 cc.Brightness = -0.06 cc.TintColor = Color3.fromRGB(206, 236, 214) cc.Enabled = false cc.Parent = Lighting
	local home = Instance.new("Folder") home.Name = "Тепло" home.Parent = me:WaitForChild("PlayerGui")
	local pool: { any } = {}
	local acc = 0
	Run:BindToRenderStep("heat", Enum.RenderPriority.Camera.Value + 7, function(dt)
		local m = D.mac
		local on = Heat.on and m ~= nil and D.sight == true
		if on ~= Heat.live then Heat.live = on cc.Enabled = on acc = 1 if not on then for _, h in pool do h.Enabled = false end end end
		if not on then return end
		acc += dt
		if acc < 0.25 then return end
		acc = 0
		local from = workspace.CurrentCamera.CFrame.Position
		local list = {}
		for _, q in MW.All do if q ~= m and q.view.model.Parent then local d = (q.cf.Position - from).Magnitude if d < FAR then table.insert(list, { d, q.view.model, q.dead and 0.6 or 0.12 }) end end end
		for _, p in Players:GetPlayers() do local c = p ~= me and p.Character local r = c and c:FindFirstChild("HumanoidRootPart") if r then local d = (r.Position - from).Magnitude if d < FAR * 0.5 then table.insert(list, { d, c, 0.05 }) end end end
		table.sort(list, function(a, b) return a[1] < b[1] end)
		for i = 1, MANY do
			local q, h = list[i], pool[i]
			if q and not h then h = Instance.new("Highlight") h.FillColor = Color3.fromRGB(248, 255, 246) h.OutlineTransparency = 1 h.DepthMode = Enum.HighlightDepthMode.Occluded h.Parent = home pool[i] = h end
			if h then h.Enabled = q ~= nil if q then h.Adornee = q[2] h.FillTransparency = q[3] end end
		end
	end)
end
return Heat
