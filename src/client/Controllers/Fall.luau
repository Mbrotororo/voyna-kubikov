--!strict
-- Падение: оторванный кусок делится на глыбы с настоящей физикой, летят кубики и пыль.
local RunService = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local View = require(script.Parent:WaitForChild("VoxView"))
local Fall = {}

local home = Instance.new("Folder") home.Name = "Обломки" home.Parent = workspace
local HEAVY = PhysicalProperties.new(2.2, 0.7, 0.05)

-- ---------- пыль ----------
local function dust(pos: Vector3, size: Vector3, color: Color3, amount: number, big: number)
	local p = Instance.new("Part")
	p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Transparency = 1
	p.Size = Vector3.new(math.max(size.X, 1), math.max(size.Y, 1), math.max(size.Z, 1))
	p.Position = pos
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(color)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, big * 0.4), NumberSequenceKeypoint.new(0.25, big), NumberSequenceKeypoint.new(1, big * 1.7) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(1.6, 3.6)
	e.Speed = NumberRange.new(big * 0.3, big * 1.3)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 2.2
	e.Acceleration = Vector3.new(0, 1.2, 0)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-25, 25)
	e.LightInfluence = 1
	e.Enabled = false
	e.Parent = p
	p.Parent = home
	e:Emit(amount)
	task.delay(4, p.Destroy, p)
end
Fall.dust = dust

-- ---------- мелкие кубики ----------
local chips: { { p: Part, t: number } } = {}
local free: { Part } = {}
local MAXCHIP = 260
local function chip(pos: Vector3, k: any, vel: Vector3)
	local p = table.remove(free)
	if not p then
		if #chips >= MAXCHIP then local o = table.remove(chips, 1) :: any p = o.p
		else
			p = Instance.new("Part")
			p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
			p.CanTouch = false p.CanQuery = false p.CollisionGroup = "Chip"
		end
	end
	local q = p :: Part
	local s = 0.55 + math.random() * 0.45
	q.Size = Vector3.new(s, s, s)
	View.paint(q, k)
	q.CFrame = CFrame.new(pos) * CFrame.Angles(math.random() * 6, math.random() * 6, 0)
	q.Anchored = false
	q.Parent = home
	q.AssemblyLinearVelocity = vel
	q.AssemblyAngularVelocity = Vector3.new(math.random(-18, 18), math.random(-18, 18), math.random(-18, 18))
	table.insert(chips, { p = q, t = os.clock() + 2.5 + math.random() * 3 })
end
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	for i = #chips, 1, -1 do
		local c = chips[i]
		if t > c.t then
			local s = c.p.Size.X * 0.86
			if s < 0.12 or c.p.Position.Y < -40 then c.p.Anchored = true c.p.Parent = nil table.insert(free, c.p) table.remove(chips, i)
			else c.p.Size = Vector3.new(s, s, s) end
		end
	end
end)

-- кубики, выбитые ударом
function Fall.spray(o: View.Obj, pos: Vector3, h: Vox.Hit, r: number, burn: boolean)
	local bag = {}
	for m, n in h.mats do for _ = 1, math.min(math.ceil(n / math.max(h.n, 1) * 24), 24) do table.insert(bag, m) end end
	if #bag == 0 then return end
	local cam = workspace.CurrentCamera.CFrame.Position
	local out = (cam - pos).Magnitude > 0.1 and (cam - pos).Unit or Vector3.yAxis
	local cnt = burn and math.min(70, 16 + h.n // 5) or math.min(14, 3 + h.n // 2)
	local v = burn and 62 or 18
	for _ = 1, cnt do
		local d = Vector3.new(math.random() - 0.5, math.random() * 0.8, math.random() - 0.5) * 2
		chip(pos + d * r * 0.5, o.look[bag[math.random(#bag)]], (d + out * 0.9) * v * (0.4 + math.random() * 0.8))
	end
	local c = o.look[bag[1]].c
	dust(pos, Vector3.one * r, c:Lerp(Color3.fromRGB(190, 180, 165), 0.6), burn and 26 or 5, burn and r * 1.9 or 2.6)
end

-- ---------- глыбы ----------
local tmp: { number } = {}
local function piecePart(k: any, size: Vector3, pos: Vector3): Part
	local q = Instance.new("Part")
	q.Size = size
	q.Position = pos
	q.TopSurface = Enum.SurfaceType.Smooth q.BottomSurface = Enum.SurfaceType.Smooth
	q.CanTouch = false q.CanQuery = false
	q.CollisionGroup = "Chunk"
	q.CustomPhysicalProperties = HEAVY
	View.paint(q, k)
	return q
end

function Fall.piece(o: View.Obj, p: Vox.Piece)
	local b = p.body
	local at = o.at + Vector3.new(p.x, p.y, p.z)
	local small = b.n < 90
	local model = Instance.new("Model") model.Name = "Кусок"
	-- размер глыбы: чтобы их было не больше пяти десятков
	local g = small and 64 or math.clamp(math.ceil((b.nx * b.ny * b.nz / 46) ^ (1 / 3)), 5, 16)
	local lean = Vector3.new(p.lean[1], 0, p.lean[2])
	local tall = b.ny > 14 and lean.Magnitude > 0.35
	local roots: { Part } = {}
	local links: { Instance } = {}
	local prev: Part? = nil
	for gy = 0, (b.ny - 1) // g do
		for gz = 0, (b.nz - 1) // g do
			for gx = 0, (b.nx - 1) // g do
				local sub = Vox.new(math.min(g, b.nx - gx * g), math.min(g, b.ny - gy * g), math.min(g, b.nz - gz * g), false)
				local any = false
				for y = 0, sub.ny - 1 do for z = 0, sub.nz - 1 do for x = 0, sub.nx - 1 do
					local m = buffer.readu8(b.v, gx * g + x + b.nx * (gz * g + z + b.nz * (gy * g + y)))
					if m ~= 0 then buffer.writeu8(sub.v, x + sub.nx * (z + sub.nz * y), m) any = true end
				end end end
				if not any then continue end
				local root: Part? = nil
				local vol = 0
				local made = {}
				for cy = 0, (sub.ny - 1) // 16 do for cz = 0, (sub.nz - 1) // 16 do for cx = 0, (sub.nx - 1) // 16 do
					local n = Vox.mesh(sub, cx, cy, cz, tmp)
					for i = 1, n, 7 do
						local s = Vector3.new(tmp[i + 3], tmp[i + 4], tmp[i + 5])
						local q = piecePart(o.look[tmp[i + 6]], s * 0.985, at + Vector3.new(gx * g + tmp[i], gy * g + tmp[i + 1], gz * g + tmp[i + 2]) + s / 2)
						q.Parent = model
						table.insert(made, q)
						local vv = s.X * s.Y * s.Z
						if vv > vol then vol = vv root = q end
					end
				end end end
				local rt = root :: Part
				for _, q in made do
					if q ~= rt then local w = Instance.new("WeldConstraint") w.Part0 = rt w.Part1 = q w.Parent = rt end
				end
				table.insert(roots, rt)
				if tall and prev then
					local w = Instance.new("WeldConstraint") w.Part0 = prev w.Part1 = rt w.Parent = rt
					table.insert(links, w)
				end
				prev = rt
			end
		end
	end
	model.Parent = home
	local size = Vector3.new(b.nx, b.ny, b.nz)
	local mid = at + size / 2
	local foot = Vector3.new(mid.X, at.Y, mid.Z)
	local axis = lean.Magnitude > 0.01 and Vector3.yAxis:Cross(lean.Unit) or Vector3.zero
	local spin = axis * lean.Magnitude * (tall and 0.75 or 0.35)
	for _, rt in roots do
		if not tall then rt.AssemblyAngularVelocity = spin + Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * (small and 5 or 1.2) end
		rt.AssemblyLinearVelocity = spin:Cross(rt.Position - foot) + Vector3.new((math.random() - 0.5) * 3, -4, (math.random() - 0.5) * 3)
	end
	if tall and roots[1] then roots[1].AssemblyAngularVelocity = spin end
	if small then
		task.delay(2.6, function() model:Destroy() end)
		return
	end
	-- высокий кусок сначала валится целиком, потом раскалывается
	local crack = tall and 1.15 or 0
	task.delay(crack, function() for _, w in links do w:Destroy() end end)
	local col = Color3.fromRGB(196, 186, 170)
	dust(foot + Vector3.new(0, 2, 0), Vector3.new(size.X, 3, size.Z), col, math.min(60, 14 + b.n // 200), 13)
	task.delay(0.7 + crack * 0.6, function()
		dust(foot + lean * size.Y * 0.4 + Vector3.new(0, 4, 0), Vector3.new(size.X * 1.2, 6, size.Z * 1.2), col, math.min(110, 24 + b.n // 120), 19)
	end)
	task.delay(Fall.LIVE + crack, function()
		local all = model:GetChildren()
		for step = 1, 8 do
			for _, q in all do if q:IsA("BasePart") then q.Transparency = math.max(q.Transparency, step / 8) end end
			task.wait(0.06)
		end
		model:Destroy()
	end)
end
Fall.LIVE = 5

return Fall
