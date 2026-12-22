--!strict
-- Пробные инструменты, пока нет настоящего оружия: 1 кувалда, 2 пушка.
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Tools = { order = 50 }

function Tools.start()
	local use = RS:WaitForChild("Use")
	local cam = workspace.CurrentCamera
	me.CameraMode = Enum.CameraMode.LockFirstPerson
	local held = "hammer"
	local swing = 0
	local down = false

	local function mk(size: Vector3, c: Color3, m: Enum.Material, at: CFrame, root: Part?, model: Model): Part
		local p = Instance.new("Part")
		p.Size = size p.Color = c p.Material = m p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
		p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
		p.Anchored = root == nil
		p.CFrame = root and root.CFrame * at or at
		p.Parent = model
		if root then local w = Instance.new("WeldConstraint") w.Part0 = root w.Part1 = p w.Parent = p end
		return p
	end
	local function build(kind: string): Model
		local m = Instance.new("Model") m.Name = kind
		local C = Color3.fromRGB
		if kind == "hammer" then
			local root = mk(Vector3.new(0.12, 1.9, 0.12), C(150, 104, 60), Enum.Material.Wood, CFrame.new(), nil, m)
			for i = 0, 3 do mk(Vector3.new(0.16, 0.16, 0.16), C(40, 40, 44), Enum.Material.SmoothPlastic, CFrame.new(0, -0.8 + i * 0.17, 0), root, m) end
			mk(Vector3.new(0.42, 0.42, 0.9), C(88, 92, 100), Enum.Material.Metal, CFrame.new(0, 0.95, 0), root, m)
			mk(Vector3.new(0.5, 0.5, 0.14), C(122, 126, 134), Enum.Material.Metal, CFrame.new(0, 0.95, 0.42), root, m)
			mk(Vector3.new(0.5, 0.5, 0.14), C(122, 126, 134), Enum.Material.Metal, CFrame.new(0, 0.95, -0.42), root, m)
			mk(Vector3.new(0.44, 0.1, 0.5), C(214, 168, 44), Enum.Material.SmoothPlastic, CFrame.new(0, 0.72, 0), root, m)
			m.PrimaryPart = root
		else
			local root = mk(Vector3.new(0.5, 0.5, 2.6), C(74, 86, 58), Enum.Material.Metal, CFrame.new(), nil, m)
			mk(Vector3.new(0.62, 0.62, 0.3), C(54, 62, 44), Enum.Material.Metal, CFrame.new(0, 0, -1.25), root, m)
			mk(Vector3.new(0.7, 0.7, 0.4), C(54, 62, 44), Enum.Material.Metal, CFrame.new(0, 0, 1.2), root, m)
			mk(Vector3.new(0.16, 0.5, 0.2), C(40, 40, 44), Enum.Material.SmoothPlastic, CFrame.new(0, -0.45, 0.1), root, m)
			mk(Vector3.new(0.1, 0.3, 0.34), C(40, 40, 44), Enum.Material.SmoothPlastic, CFrame.new(-0.24, 0.38, -0.2), root, m)
			m.PrimaryPart = root
		end
		return m
	end
	local models = { hammer = build("hammer"), cannon = build("cannon") }
	local function pick(kind: string)
		held = kind
		for k, m in models do m.Parent = k == kind and cam or nil end
	end
	pick("hammer")

	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local function aim(dist: number): (Vector3?, Vector3)
		rp.FilterDescendantsInstances = { cam, me.Character :: any }
		local r = workspace:Raycast(cam.CFrame.Position, cam.CFrame.LookVector * dist, rp)
		if r then return r.Position - r.Normal * 0.4, r.Normal end
		return nil, Vector3.yAxis
	end
	local busy = 0
	local function fire()
		local t = os.clock()
		if t < busy then return end
		if held == "hammer" then
			busy = t + 0.42
			swing = t
			task.delay(0.14, function()
				local pos = aim(11)
				if pos then use:FireServer("hammer", pos) end
			end)
		else
			busy = t + 0.65
			swing = t
			local pos = aim(800)
			if pos then use:FireServer("cannon", pos) end
		end
	end
	UIS.InputBegan:Connect(function(i, gp)
		if gp then return end
		if i.KeyCode == Enum.KeyCode.One then pick("hammer") elseif i.KeyCode == Enum.KeyCode.Two then pick("cannon")
		elseif i.UserInputType == Enum.UserInputType.MouseButton1 then down = true fire() end
	end)
	UIS.InputEnded:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 then down = false end end)

	local bob = 0
	Run:BindToRenderStep("held", Enum.RenderPriority.Camera.Value + 1, function(dt)
		if down then fire() end
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local sp = root and (root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)).Magnitude or 0
		bob += dt * math.min(sp, 20) * 0.55
		local a = os.clock() - swing
		local m = models[held] :: Model
		local base
		if held == "hammer" then
			local k = a < 0.14 and a / 0.14 or a < 0.42 and 1 - (a - 0.14) / 0.28 or 0
			k = k * k * (3 - 2 * k)
			base = CFrame.new(1.0 - 0.75 * k, -0.95 + 0.1 * k, -1.7 - 0.5 * k) * CFrame.Angles(-0.25 - 1.15 * k, -0.25 + 0.35 * k, -0.18 + 0.3 * k)
		else
			local k = a < 0.35 and (1 - a / 0.35) ^ 2 or 0
			base = CFrame.new(0.95, -0.75, -1.5 + 0.5 * k) * CFrame.Angles(0.12 * k, 0.03, 0)
		end
		base *= CFrame.new(math.sin(bob) * 0.03, math.abs(math.cos(bob)) * 0.03, 0)
		m:PivotTo(cam.CFrame * base)
	end)

	-- полёт снаряда
	RS:WaitForChild("Shot").OnClientEvent:Connect(function(from: Vector3, to: Vector3, fly: number)
		local p = Instance.new("Part")
		p.Size = Vector3.new(0.5, 0.5, 2) p.Color = Color3.fromRGB(255, 196, 96) p.Material = Enum.Material.Neon
		p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false
		p.Parent = workspace
		local t0 = os.clock()
		while true do
			local k = (os.clock() - t0) / math.max(fly, 0.01)
			if k >= 1 then break end
			p.CFrame = CFrame.lookAt(from:Lerp(to, k), to)
			task.wait()
		end
		p:Destroy()
		local f = Instance.new("Part")
		f.Shape = Enum.PartType.Ball f.Material = Enum.Material.Neon f.Color = Color3.fromRGB(255, 190, 90)
		f.Anchored = true f.CanCollide = false f.CanQuery = false f.CanTouch = false f.Position = to f.Parent = workspace
		local l = Instance.new("PointLight") l.Range = 40 l.Brightness = 6 l.Color = f.Color l.Parent = f
		for i = 1, 7 do f.Size = Vector3.one * (3 + i * 1.5) f.Transparency = i / 7 l.Brightness = 6 * (1 - i / 7) task.wait() end
		f:Destroy()
	end)
end

return Tools
