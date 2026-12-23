-- Купол парашюта у всех и управление своим: WASD смещает, падает ровно и мягко.
local CS = game:GetService("CollectionService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Chute = { order = 58 }
local V, CF, rad = Vector3.new, CFrame.new, math.rad
local domes: { [Model]: any } = {}
local TINT = { red = { Color3.fromRGB(146, 52, 40), Color3.fromRGB(176, 168, 146) }, blue = { Color3.fromRGB(44, 78, 136), Color3.fromRGB(176, 172, 158) } }
local function bit(size, color)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size, p.Color, p.Material = size, color, Enum.Material.Fabric
	return p
end
-- купол: клинья по кругу в четыре ряда, стропы к плечам
local function build(side)
	local q = { list = {}, t = 0 }
	local tint = TINT[side] or TINT.red
	local R, N = 9, 16
	for i = 0, N - 1 do
		local a = (i + 0.5) / N * math.pi * 2
		for j = 0, 3 do
			local u0, u1 = rad(8 + j * 20), rad(8 + (j + 1) * 20)
			local p0, p1 = V(math.sin(u0) * R, math.cos(u0) * R * 0.72, 0), V(math.sin(u1) * R, math.cos(u1) * R * 0.72, 0)
			local mid = (p0 + p1) / 2
			local w = 2 * math.pi * math.max(p1.X, 1.4) / N * 1.03
			local p = bit(V((p1 - p0).Magnitude * 1.05, 0.12, w), tint[i % 2 + 1])
			local ang = math.atan2(p1.Y - p0.Y, p1.X - p0.X)
			table.insert(q.list, { p = p, o = CFrame.Angles(0, a, 0) * CF(mid) * CFrame.Angles(0, 0, ang) })
		end
		if i % 2 == 0 then
			local top = CFrame.Angles(0, a, 0) * V(R * 0.99, R * 0.02, 0)
			local low = V(math.sign(math.cos(a)) * 0.9, -13.4, 0)
			local l = bit(V(0.05, 0.05, (top - low).Magnitude), Color3.fromRGB(214, 210, 198))
			l.CastShadow = false
			table.insert(q.list, { p = l, o = CFrame.lookAt((top + low) / 2, low), top = top, low = low })
		end
	end
	return q
end
-- купол для ядерной бомбы: раскрывается над корпусом body и летит с ним, пока тот есть
function Chute.bomb(body: BasePart, size: number, vel: () -> Vector3)
	local q = build("red")
	local m = Instance.new("Model") m.Name = "Купол бомбы"
	for i, e in q.list do e.size = e.p.Size e.p.Parent = m if e.p.Color.G < 0.4 then e.p.Color = Color3.fromRGB(196, 98, 40) end end
	m.Parent = workspace
	local t, up, con = 0, Vector3.yAxis, nil
	con = Run.RenderStepped:Connect(function(dt)
		t += dt
		if not body.Parent then con:Disconnect() m:Destroy() return end
		local v = vel()
		if v.Magnitude > 1 then up = up:Lerp(-v.Unit, 1 - math.exp(-3 * dt)).Unit end
		local k = math.clamp((t - 0.5) / 1.4, 0, 1) k = k * k * (3 - 2 * k) -- сначала падает, потом купол наполняется
		local wide, tall = size * (0.08 + 0.92 * k), size * (0.5 + 0.5 * k)
		local side = up:Cross(Vector3.zAxis).Magnitude > 0.05 and up:Cross(Vector3.zAxis).Unit or Vector3.xAxis
		local at = CFrame.fromMatrix(body.Position + up * (13.4 * tall + body.Size.Z * 0.45), side, up)
		for _, e in q.list do
			local s = Vector3.new(wide, tall, wide)
			if e.top then -- стропа от края купола к бомбе
				local a, b = e.top * s, e.low * s
				e.p.Size = Vector3.new(0.09 * size, 0.09 * size, (a - b).Magnitude)
				e.p.CFrame = at * CFrame.lookAt((a + b) / 2, b)
			else
				e.p.Size = e.size * Vector3.new((wide + tall) / 2, size, wide)
				e.p.CFrame = at * (CFrame.new(e.o.Position * s) * e.o.Rotation)
			end
			e.p.Transparency = t < 0.5 and 1 or 0
		end
	end)
end
local function set(ch: Model)
	local on = ch:GetAttribute("Chute")
	if on and not domes[ch] then
		local q = build(ch:GetAttribute("Side"))
		q.home = Instance.new("Model") q.home.Name = "Парашют"
		for _, e in q.list do e.p.Parent = q.home end
		q.home.Parent = workspace
		domes[ch] = q
	elseif not on and domes[ch] then
		local q = domes[ch]
		q.stop = 0 -- купол опадает
	end
end
function Chute.start()
	local function add(ch) ch:GetAttributeChangedSignal("Chute"):Connect(function() set(ch) end) set(ch) end
	CS:GetInstanceAddedSignal("Man"):Connect(add)
	for _, m in CS:GetTagged("Man") do add(m) end
	-- свой спуск
	local mover, vel = nil, Vector3.zero
	Run.Heartbeat:Connect(function(dt)
		local ch = me.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart")
		local h = ch and ch:FindFirstChildOfClass("Humanoid")
		local on = r and ch:GetAttribute("Chute")
		if on and h.Health > 0 and not r.Anchored then
			if not mover or mover.Parent ~= r then
				if mover then mover:Destroy() end
				local a = Instance.new("Attachment") a.Name = "Стропы" a.Parent = r
				mover = Instance.new("LinearVelocity") mover.Attachment0 = a mover.MaxForce = math.huge mover.RelativeTo = Enum.ActuatorRelativeTo.World mover.Parent = r
				vel = typeof(on) == "Vector3" and on * V(0.6, 0.3, 0.6) + V(0, 12, 0) or Vector3.zero
			end
			local want = h.MoveDirection * 24 + V(0, -17, 0)
			vel = vel:Lerp(want, 1 - math.exp(-1.7 * dt))
			mover.VectorVelocity = vel
		elseif mover then
			local a = mover.Attachment0
			mover:Destroy() mover = nil
			if a then a:Destroy() end
		end
	end)
	Run.RenderStepped:Connect(function(dt)
		for ch, q in domes do
			local r = ch:FindFirstChild("HumanoidRootPart")
			q.t += dt
			if q.stop then q.stop += dt end
			if not ch.Parent or q.stop and q.stop > 2.2 then q.home:Destroy() domes[ch] = nil continue end
			local parts, cfs = {}, {}
			local k = math.clamp((q.t - 0.25) / 0.8, 0.03, 1) k = 1 - (1 - k) ^ 3
			if r and not q.stop then
				local v = r.AssemblyLinearVelocity
				local tilt = CFrame.Angles(math.clamp(v.Z * 0.006, -0.3, 0.3) + math.sin(q.t * 1.3) * 0.05, 0, math.clamp(-v.X * 0.006, -0.3, 0.3) + math.cos(q.t * 1.1) * 0.05)
				q.at = CF(r.Position + V(0, 1, 0)) * tilt * CF(0, 13.4, 0)
			end
			if not q.at then continue end
			local fall = q.stop and CF(q.stop * 3, -math.min(q.stop * 9, 14), 0) * CFrame.Angles(0, 0, -math.min(q.stop, 1.2) * 0.9) or CF()
			for _, e in q.list do
				local o = e.o
				table.insert(parts, e.p)
				table.insert(cfs, q.at * fall * (CF(o.Position * V(k, 1, k)) * o.Rotation))
				if q.stop then e.p.Transparency = math.clamp((q.stop - 1.2) / 1, 0, 1) end
			end
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end)
end
return Chute
