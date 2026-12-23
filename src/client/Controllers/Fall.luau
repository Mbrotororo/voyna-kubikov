--!native
-- Осыпание и взрывы. Кусок дома делится на глыбы, они кренятся, летят и у земли рассыпаются на кубики,
-- кубики разлетаются дугой, подпрыгивают, ложатся и тают. Всё считаем сами, физика Roblox не нужна:
-- глыбы не застревают в стенах и не дёргаются, а сотни деталей двигаются одним вызовом.
local Run = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local Ground = require(RS.Shared.Ground)
local Props = require(RS.Shared.MapProps)
local MH = require(RS.Shared.MapHomes)
local Map = require(RS.Shared.Map)
local View = require(script.Parent:WaitForChild("VoxView")) :: any
local Mesh = require(script.Parent:WaitForChild("MapMesh")) :: any
local Fx = require(script.Parent:WaitForChild("MapFx")) :: any
local Fall = {}

local V, rnd = Vector3.new, math.random
local home = Instance.new("Folder") home.Name = "Обломки" home.Parent = workspace
local phone = View.Phone
Fall.MAXCUBES = phone and 450 or 2400 -- мелкие кубики в воздухе и на земле
Fall.FAR = phone and 900 or 2600 -- дальше этого обвал видно только по пыли
local GRAV, CUBEGRAV = 92, 78

local function under(p: Vector3): number return Ground.under(p.X, p.Y, p.Z) end
local function eye(): Vector3 return workspace.CurrentCamera.CFrame.Position end
local function wild(k: number): Vector3 return V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5) * 2 * k end

local pool: { Part } = {}
local function take(): Part
	local p = table.remove(pool)
	if p then return p end
	p = Instance.new("Part")
	p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	return p
end
local function give(p: Part)
	if #pool < 3000 then p.Parent = nil table.insert(pool, p) else p:Destroy() end
end

-- ---------- пыль и дым ----------
local puffs = 0
local function dust(pos: Vector3, size: Vector3, color: Color3, amount: number, big: number, rise: number?)
	if puffs > (phone and 10 or 30) then return end
	puffs += 1
	if phone then amount = math.ceil(amount * 0.4) end
	local p = Instance.new("Part")
	p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Transparency = 1
	p.Size = V(math.max(size.X, 1), math.max(size.Y, 1), math.max(size.Z, 1))
	p.Position = pos
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(color)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, math.min(big * 0.4, 10)), NumberSequenceKeypoint.new(0.25, math.min(big, 10)), NumberSequenceKeypoint.new(1, math.min(big * 1.7, 10)) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.5, 0.6), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(1.8, 4.2)
	e.Speed = NumberRange.new(big * 0.3, big * 1.3)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 2.2
	e.Acceleration = V(0, rise or 1.2, 0)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-25, 25)
	e.LightInfluence = 1
	e.Enabled = false
	e.Parent = p
	p.Parent = home
	e:Emit(amount)
	task.delay(4.5, function() puffs -= 1 p:Destroy() end)
end
Fall.dust = dust

-- ---------- кубики ----------
-- p деталь, s размер, x место, v скорость, r поворот, w вращение, g высота земли, c когда её уточнить, t когда таять
type Cube = { p: Part, s: number, x: Vector3, v: Vector3, r: CFrame, w: Vector3, g: number, c: number, t: number, rest: boolean, ember: boolean }
local cubes: { Cube } = {}
local function cube(pos: Vector3, look: any, vel: Vector3, size: number, life: number, ember: boolean?)
	local c: Cube
	if #cubes >= Fall.MAXCUBES then -- запас кончился: берём случайный из старых
		local i = rnd(1, math.max(1, #cubes // 3))
		c = table.remove(cubes, i) :: Cube
	else c = { p = take() } :: any end
	local p = c.p
	p.Size = V(size, size, size)
	p.CastShadow = false
	View.paint(p, look)
	local now = os.clock()
	c.s, c.x, c.v, c.w = size, pos, vel, wild(9)
	c.r = CFrame.Angles(rnd() * 6, rnd() * 6, rnd() * 6)
	c.g, c.c = under(pos), now + 0.15 + rnd() * 0.1
	c.t, c.rest, c.ember = now + life, false, ember == true
	p.CFrame = c.r + pos
	p.Parent = home
	table.insert(cubes, c)
end

-- ---------- глыбы ----------
-- chunk: x середина, h полвысоты, r поворот, v, w, parts, off (места деталей), looks (какими кубиками осыпается), k сколько кубиков
-- shed: сколько кубиков ещё осыплется в полёте, long: кубики по всей длине (дерево), own: детали не из запаса
type Chunk = { shed: number, long: number?, own: boolean?, x: Vector3, h: number, r: CFrame, v: Vector3, w: Vector3, parts: { Part }, off: { CFrame }, looks: { any }, k: number, g: number, c: number, wait: number, hop: boolean }
type Group = { chunks: { Chunk }, lean: boolean, axis: Vector3, foot: Vector3, th: number, om: number, stop: number, t: number }
local groups: { Group } = {}

local lastPuff = 0
local function scrap(c: Chunk) -- убрать детали глыбы
	for _, p in c.parts do if c.own then p:Destroy() else give(p) end end
	c.parts = {}
end
local function crumble(c: Chunk)
	local now = os.clock()
	for _ = 1, c.k do
		local d = wild(1)
		local at = c.x + V(d.X, d.Y * 0.8, d.Z) * c.h
		local L = c.long
		if L then at = c.x + c.r * V(d.X * c.h * 0.5, L * (rnd() - 0.5), d.Z * c.h * 0.5) end
		cube(at, c.looks[rnd(#c.looks)], c.v * V(0.35, -0.16, 0.35) + V(d.X * 17, 8 + rnd() * 22, d.Z * 17), 0.55 + rnd() * 0.65, 3 + rnd() * 4)
	end
	if now - lastPuff > 0.07 then
		lastPuff = now
		Fx.crumb(c.x, math.clamp(c.h * 1.6, 4, 12), c.looks[1].c:Lerp(Color3.fromRGB(176, 166, 150), 0.65))
	end
	scrap(c)
end

-- с глыбы в полёте сыплются мелкие кубики
local function flake(c: Chunk, at: Vector3, v: Vector3, chance: number)
	if c.shed <= 0 or rnd() > chance then return end
	c.shed -= 1
	local d = wild(1)
	cube(at + d * c.h * 0.9, c.looks[rnd(#c.looks)], v + V(d.X * 9, 2 + rnd() * 8, d.Z * 9), 0.55 + rnd() * 0.6, 2.5 + rnd() * 3.5)
end

local bp: { BasePart }, bc: { CFrame } = {}, {}
Run.Heartbeat:Connect(function(dt)
	dt = math.min(dt, 0.05)
	local now = os.clock()
	local n = 0
	-- глыбы
	for gi = #groups, 1, -1 do
		local G = groups[gi]
		G.t += dt
		if G.lean then -- валится целиком вокруг подрубленного края
			G.om += dt * (0.55 + 2.6 * math.sin(math.min(G.th, 1.5)))
			G.th += G.om * dt
			local turn = CFrame.fromAxisAngle(G.axis, G.th)
			for _, c in G.chunks do
				local cf = turn * CFrame.new(c.x - G.foot) + G.foot
				if G.th > 0.25 then flake(c, cf.Position, (G.axis * G.om):Cross(cf.Position - G.foot) * 0.6, dt * (c.long and 24 or 5)) end
				for i, p in c.parts do n += 1 bp[n] = p bc[n] = cf * c.off[i] end
			end
			if G.th > G.stop then
				G.lean = false
				local w = G.axis * G.om
				for _, c in G.chunks do
					local cf = turn * CFrame.new(c.x - G.foot) + G.foot
					c.x, c.r = cf.Position, cf.Rotation
					c.v = w:Cross(c.x - G.foot) * 0.9 + wild(4)
					c.w = w + wild(1.6)
					c.g = Ground.height(c.x.X, c.x.Z)
				end
			end
			continue
		end
		for i = #G.chunks, 1, -1 do
			local c = G.chunks[i]
			if c.wait > 0 then -- верхние начинают падать чуть позже: волна идёт снизу вверх
				c.wait -= dt
				continue
			end
			c.v -= V(0, GRAV * dt, 0)
			c.x += c.v * dt
			local a = c.w.Magnitude * dt
			if a > 1e-5 then c.r = CFrame.fromAxisAngle(c.w.Unit, a) * c.r end
			if now > c.c then c.c = now + 0.15 c.g = Ground.height(c.x.X, c.x.Z) end
			if c.x.Y - c.h * 0.7 < c.g then
				if c.hop and c.v.Y < -20 then -- редкая глыба подпрыгивает и рассыпается со второго раза
					c.hop = false
					c.x = V(c.x.X, c.g + c.h * 0.7, c.x.Z)
					c.v = V(c.v.X * 0.7, -c.v.Y * 0.26, c.v.Z * 0.7)
					c.w = wild(3)
				else
					crumble(c)
					table.remove(G.chunks, i)
					continue
				end
			end
			-- глыба тает в полёте: с неё сыплются мелкие кубики
			flake(c, c.x, c.v * 0.55, dt * 9)
			local cf = c.r + c.x
			for j, p in c.parts do n += 1 bp[n] = p bc[n] = cf * c.off[j] end
		end
		if #G.chunks == 0 or G.t > 14 then
			for _, c in G.chunks do scrap(c) end
			table.remove(groups, gi)
		end
	end
	-- кубики
	local slow = math.exp(-0.45 * dt)
	for i = #cubes, 1, -1 do
		local c = cubes[i]
		if not c.rest then
			c.v = V(c.v.X * slow, math.max(c.v.Y - CUBEGRAV * dt, -70), c.v.Z * slow)
			c.x += c.v * dt
			if now > c.c then c.c = now + 0.22 c.g = under(c.x) end
			local a = c.w.Magnitude * dt
			if a > 1e-5 then c.r = CFrame.fromAxisAngle(c.w.Unit, a) * c.r end
			local floor = c.g + c.s / 2
			if c.x.Y < floor then
				c.x = V(c.x.X, floor, c.x.Z)
				if c.v.Y > -9 then -- лёг ровно на грань
					c.rest = true
					local _, yaw = c.r:ToEulerAnglesYXZ()
					c.r = CFrame.Angles(0, yaw, 0)
				else
					c.v = V(c.v.X * 0.55, -c.v.Y * 0.36, c.v.Z * 0.55)
					c.w *= 0.6
				end
			end
			n += 1 bp[n] = c.p bc[n] = c.r + c.x
		end
		if now > c.t then
			c.s *= 0.88
			if c.s < 0.12 then
				give(c.p)
				table.remove(cubes, i)
			else c.p.Size = V(c.s, c.s, c.s) end
		elseif c.ember and rnd() < 0.05 then c.p.Color = Color3.fromRGB(255, 90 + rnd(110), 40) end
	end
	for i = n + 1, #bp do bp[i] = nil bc[i] = nil end
	if n > 0 then workspace:BulkMoveTo(bp, bc, Enum.BulkMoveMode.FireCFrameChanged) end
end)

-- ---------- удар выбил кубики ----------
function Fall.spray(o: any, pos: Vector3, h: Vox.Hit, r: number, burn: boolean)
	local d0 = (eye() - pos).Magnitude
	if d0 > Fall.FAR then return end
	local bag = {}
	for m, n in h.mats do for _ = 1, math.min(math.ceil(n / math.max(h.n, 1) * 24), 24) do table.insert(bag, m) end end
	if #bag == 0 then return end
	local mid = o.at + o.size / 2
	local out = pos - V(mid.X, pos.Y, mid.Z) -- наружу от дома
	out = out.Magnitude > 0.1 and out.Unit or Vector3.yAxis
	local cnt = burn and math.min(150, 24 + h.n // 5) or math.min(16, 4 + h.n // 2)
	if phone or d0 > 900 then cnt = cnt // 3 end
	local v = burn and 40 + r * 3.4 or 17
	for _ = 1, cnt do
		local d = V(rnd() - 0.5, rnd() * 0.9 + 0.1, rnd() - 0.5) * 2
		cube(pos + d * r * 0.5, o.look[bag[rnd(#bag)]], (d + out * 0.8) * v * (0.35 + rnd() * 0.75), 0.5 + rnd() * 0.6, 3 + rnd() * 4)
	end
	local tint = o.look[bag[1]].c:Lerp(Color3.fromRGB(180, 170, 154), 0.6)
	if burn and h.n > 30 then for _ = 1, phone and 1 or 3 do Fx.crumb(pos + wild(1) * r * 0.6 + out * r * 0.5, r * 1.7, tint) end
	else dust(pos, Vector3.one * r, tint, 5, 2.6) end
end

-- ---------- оторванный кусок ----------
-- done вызывается, когда глыбы нарисованы и дом можно перерисовать без них
function Fall.piece(o: any, p: Vox.Piece, from: Vector3, r: number, done: () -> ())
	local b = p.body
	local at = o.at + V(p.x, p.y, p.z)
	local size = V(b.nx, b.ny, b.nz)
	local mid = at + size / 2
	local away = (eye() - mid).Magnitude
	local tan = Color3.fromRGB(196, 186, 170)
	if away > Fall.FAR then
		done()
		if b.n > 1500 then Fx.roll(V(mid.X, at.Y, mid.Z), size, tan, 0.8) end
		return
	end
	task.spawn(function()
		-- большой дом и слабое устройство: глыбы из клеток покрупнее
		local k = b.n > 5000 and 2 or 1
		if (phone or away > 900) and b.n > 1500 then k *= 2 end
		local body = k > 1 and Vox.coarse(b, k) or b
		local g = b.n < 90 and 16 or math.clamp(math.ceil((body.nx * body.ny * body.nz / (phone and 40 or 130)) ^ (1 / 3)), 3, 16)
		local lean = V(p.lean[1], 0, p.lean[2])
		local tall = b.ny > 14 and lean.Magnitude > 0.35
		local chunks: { Chunk } = {}
		local tmp: { number } = {}
		local t0 = os.clock()
		for gy = 0, (body.ny - 1) // g do
			for gz = 0, (body.nz - 1) // g do
				for gx = 0, (body.nx - 1) // g do
					local sub = Vox.new(math.min(g, body.nx - gx * g), math.min(g, body.ny - gy * g), math.min(g, body.nz - gz * g), false)
					local cells = 0
					for y = 0, sub.ny - 1 do
						for z = 0, sub.nz - 1 do
							local row = gx * g + body.nx * (gz * g + z + body.nz * (gy * g + y))
							local to = sub.nx * (z + sub.nz * y)
							for x = 0, sub.nx - 1 do
								local m = buffer.readu8(body.v, row + x)
								if m ~= 0 then buffer.writeu8(sub.v, to + x, m) cells += 1 end
							end
						end
					end
					if cells == 0 then continue end
					local half = V(sub.nx, sub.ny, sub.nz) * k / 2
					local x = at + V(gx, gy, gz) * g * k + half
					local parts, off, looks = {}, {}, {}
					for i = 1, Vox.mesh(sub, 0, 0, 0, tmp), 7 do
						local s = V(tmp[i + 3], tmp[i + 4], tmp[i + 5]) * k
						local q = take()
						q.Size = s * 0.99
						q.CastShadow = away < 400
						local look = o.look[tmp[i + 6]]
						View.paint(q, look)
						local f = CFrame.new(V(tmp[i], tmp[i + 1], tmp[i + 2]) * k + s / 2 - half)
						q.CFrame = f + x
						table.insert(parts, q) table.insert(off, f)
						if #looks < 12 then table.insert(looks, look) end
					end
					-- ракета раскидывает то, что рядом, остальное просто оседает
					local d = x - from
					local near = r >= 6 and math.max(0, 1 - d.Magnitude / (r * 3.4)) or 0
					local flat = V(d.X, 0, d.Z)
					flat = flat.Magnitude > 0.1 and flat.Unit or V(1, 0, 0)
					table.insert(chunks, {
						x = x, h = math.max(half.X, half.Y, half.Z), r = CFrame.identity,
						v = flat * (3 + 52 * near) + V(0, 58 * near * rnd(), 0) + wild(2.5), w = wild(0.7 + 3 * near),
						shed = away < 700 and rnd(0, phone and 1 or 4) or 0, parts = parts, off = off, looks = looks, k = 0, g = Ground.height(x.X, x.Z), c = 0,
						wait = near > 0.15 and 0 or gy * 0.05 + rnd() * 0.1, hop = rnd() < 0.22,
					})
					if os.clock() - t0 > 0.004 then Run.Heartbeat:Wait() t0 = os.clock() end
				end
			end
		end
		local left = math.min(Fall.MAXCUBES * 0.7, 60 + b.n / 5) * (away > 900 and 0.35 or 1)
		for _, c in chunks do
			c.k = math.max(1, math.floor(left / #chunks + rnd()))
			for _, q in c.parts do q.Parent = home end
		end
		done()
		if #chunks == 0 then return end
		local G: Group = { chunks = chunks, lean = false, axis = Vector3.yAxis, foot = V(mid.X, at.Y, mid.Z), th = 0, om = 0.12, stop = 0.7, t = 0 }
		if tall then
			local l = lean.Unit
			G.lean = true
			G.axis = Vector3.yAxis:Cross(l)
			G.foot += l * (math.abs(l.X) * b.nx + math.abs(l.Z) * b.nz) * 0.4
			G.om = r >= 8 and 0.45 or 0.15
		end
		table.insert(groups, G)
		if b.n < 400 then return end
		dust(V(mid.X, at.Y + 2, mid.Z), V(size.X, 3, size.Z), tan, math.min(40, 14 + b.n // 250), 10)
		task.wait(0.6)
		local foot = V(mid.X, 0, mid.Z) + lean * size.Y * 0.4
		Fx.roll(V(foot.X, math.min(at.Y, under(V(foot.X, at.Y + 4, foot.Z))), foot.Z), size, tan, math.clamp(b.n / 7000, 0.35, 1.8))
		Fall.shake(mid, math.min(1, b.n / 14000))
	end)
end

-- ---------- дерево падает от взрыва, камень разлетается ----------
function Fall.tree(p: any, from: Vector3, r: number)
	local base = V(p.x, p.y, p.z)
	if (eye() - base).Magnitude > (phone and 500 or 1300) then return end
	task.spawn(function()
		local K = Props.Kinds[p.kind]
		local rock = K.mat ~= "wood"
		local out = V(p.x - from.X, 0, p.z - from.Z)
		out = out.Magnitude > 0.1 and out.Unit or V(1, 0, 0)
		local looks = { { c = K.leaf, m = Enum.Material.SmoothPlastic }, { c = K.leaf:Lerp(Color3.new(0, 0, 0), 0.25), m = Enum.Material.SmoothPlastic }, { c = K.wood, m = rock and Enum.Material.Rock or Enum.Material.Wood } }
		if rock then -- камень разлетается осколками
			for _ = 1, phone and 14 or 70 do
				local d = wild(1)
				cube(base + V(d.X * 5, 3 + d.Y * 3, d.Z * 5) * p.s, looks[rnd(3)], out * (6 + r * 2) + V(d.X * 26, 14 + rnd() * r * 4, d.Z * 26), 0.7 + rnd() * 1.1, 3 + rnd() * 3)
			end
			dust(base + V(0, 3, 0), V(8, 4, 8) * p.s, K.wood, 16, 8)
			return
		end
		local parts: { BasePart } = {}
		local rot = CFrame.Angles(0, p.rot, 0)
		Mesh.put(Mesh.whole(MH.name(p.kind, p.var, Map.white), false, nil, true), (rot + base) * CFrame.new(-K.c * p.s, 0, -K.c * p.s), p.s, home, parts, true)
		local tall = MH.Size[p.kind].Y * p.s
		local mid = base + V(0, tall * 0.45, 0)
		local off = {}
		for i, q in parts do off[i] = CFrame.new(-mid) * q.CFrame end
		table.insert(groups, {
			chunks = { {
				shed = phone and 4 or 26, long = tall * 0.85, own = true, x = mid, h = 7 * p.s, r = CFrame.identity, v = Vector3.zero, w = Vector3.zero,
				parts = parts, off = off, looks = looks, k = phone and 24 or 110, g = p.y, c = 0, wait = 0, hop = false,
			} } :: any,
			lean = true, axis = Vector3.yAxis:Cross(out), foot = base, th = 0, om = math.min(0.25 + r * 0.06, 1), stop = 1.5, t = 0,
		})
		task.wait(0.3)
		dust(base + V(0, tall * 0.6, 0), V(8, 10, 8), K.leaf, 12, 5) -- сыплется листва или снег
	end)
end

-- ---------- земля из воронки ----------
function Fall.soil(x: number, z: number, r: number)
	local pos = V(x, Ground.height(x, z) + 1, z)
	if (eye() - pos).Magnitude > Fall.FAR then return end
	local paint = Ground.Paint[Ground.kind]
	local a = { c = paint.burn[2], m = paint.burn[1] }
	local b = { c = paint.main[2], m = paint.main[1] }
	for _ = 1, phone and 16 or math.min(90, 20 + r * 5) do
		local d = V(rnd() - 0.5, 0, rnd() - 0.5) * 2
		cube(pos + d * r * 0.5, rnd() < 0.6 and a or b, d * (14 + r * 2) + V(0, 26 + rnd() * (22 + r * 3), 0), 0.6 + rnd() * 0.9, 2.5 + rnd() * 3)
	end
end

-- ---------- вспышка ----------
local shakeT, shakeK = 0, 0
function Fall.shake(pos: Vector3, power: number)
	local k = power * math.clamp(1 - (eye() - pos).Magnitude / 700, 0, 1)
	if k > shakeK then shakeK = k shakeT = os.clock() end
end
Run:BindToRenderStep("boomShake", Enum.RenderPriority.Camera.Value + 2, function()
	if shakeK <= 0 then return end
	local q = shakeK * math.exp(-(os.clock() - shakeT) * 4.5)
	if q < 0.01 then shakeK = 0 return end
	local t = os.clock() * 34
	local cam = workspace.CurrentCamera
	cam.CFrame *= CFrame.Angles(math.noise(t, 1) * 0.045 * q, math.noise(t, 7) * 0.045 * q, math.noise(t, 13) * 0.06 * q)
end)

function Fall.boom(pos: Vector3, r: number)
	Fall.shake(pos, math.clamp(r / 10, 0.2, 1.4))
	Fx.boom(pos, r)
	if (eye() - pos).Magnitude > Fall.FAR then return end
	-- раскалённые кубики
	local hot = { c = Color3.fromRGB(255, 160, 60), m = Enum.Material.Neon }
	for _ = 1, phone and 5 or math.min(26, 5 + r * 2) do
		local w = V(rnd() - 0.5, rnd() * 0.9, rnd() - 0.5) * 2
		cube(pos, hot, w * (34 + r * 5), 0.22 + rnd() * 0.3, 0.8 + rnd() * 1.3, true)
	end
end

return Fall
