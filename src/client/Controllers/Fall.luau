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
local Ray = require(script.Parent:WaitForChild("GunRay")) :: any
local Fall = {}

local V, rnd = Vector3.new, math.random
local home = Instance.new("Folder") home.Name = "Обломки" home.Parent = workspace
local phone = View.Phone
Fall.MAXCUBES = phone and 450 or 2400 -- мелкие кубики в воздухе и на земле
Fall.FAR = phone and 900 or 2600 -- дальше этого обвал видно только по пыли
local GRAV, CUBEGRAV = 92, 78
local floor = math.floor
Fall.heard = nil :: ((Vector3, number) -> ())? -- сюда звук подключает GunSound: место и сила обвала (0..1)
local function noise(pos: Vector3, k: number) if Fall.heard then Fall.heard(pos, k) end end

local function under(p: Vector3): number return Ground.under(p.X, p.Y, p.Z) end
local function eye(): Vector3 return workspace.CurrentCamera.CFrame.Position end
local function wild(k: number): Vector3 return V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5) * 2 * k end

-- ---------- дома на пути обломков ----------
-- around: какие постройки рядом, один список на весь взрыв. solid: занята ли точка кубиком постройки
local function around(p: Vector3, r: number): { any }? local l = Ray.near(p.X - r, p.Z - r, p.X + r, p.Z + r) return #l > 0 and l or nil end
local built = 0
local function solid(l: { any }, x: number, y: number, z: number): any
	for _, o in l do
		local a, s = o.at, o.size
		local qx, qy, qz = x - a.X, y - a.Y, z - a.Z
		if qx < 0 or qy < 0 or qz < 0 or qx >= s.X or qy >= s.Y or qz >= s.Z then continue end
		local b = o.b
		if not b then -- дом ещё не разобран на кубики: не больше одного за раз, чтобы не дёргалось
			local now = os.clock()
			if now - built < 0.03 then continue end
			built = now
			b = View.body(o)
		end
		if buffer.readu8(b.v, floor(qx) + b.nx * (floor(qz) + b.nz * floor(qy))) ~= 0 then return o end
	end
	return nil
end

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
-- l постройки рядом, free: вылетел из стены и теперь об неё бьётся, on: лежит на постройке, а не на земле
type Cube = { p: Part, s: number, x: Vector3, v: Vector3, r: CFrame, w: Vector3, g: number, c: number, t: number, rest: boolean, ember: boolean, l: { any }?, free: boolean, on: boolean, look: any }
local cubes: { Cube } = {}
local born = 0 -- сколько кубиков появилось за этот кадр
local BIRTH = phone and 60 or 170
-- ground: высота земли, если она уже известна
local function cube(pos: Vector3, look: any, vel: Vector3, size: number, life: number, l: { any }?, ember: boolean?, ground: number?)
	if born >= BIRTH then return end -- рушится сразу много: лишние кубики никто не заметит, а рывок заметит
	born += 1
	local c: Cube
	local fresh = #cubes < Fall.MAXCUBES
	if fresh then c = { p = take() } :: any
	else -- запас кончился: из трёх случайных берём тот, что раньше растает
		c = cubes[rnd(#cubes)]
		for _ = 1, 2 do local q = cubes[rnd(#cubes)] if q.t < c.t then c = q end end
	end
	local p = c.p
	p.Size = V(size, size, size)
	if c.look ~= look or c.ember then c.look = look View.paint(p, look) end
	local now = os.clock()
	c.s, c.x, c.v, c.w = size, pos, vel, wild(9)
	c.r = CFrame.Angles(rnd() * 6, rnd() * 6, rnd() * 6)
	c.g, c.c = ground or under(pos), now + 0.15 + rnd() * 0.1
	c.t, c.rest, c.ember = now + life, false, ember == true
	c.l, c.free, c.on = l, false, false
	p.CFrame = c.r + pos
	if fresh then
		p.CastShadow = false
		p.Parent = home
		table.insert(cubes, c)
	end
end

-- ---------- глыбы ----------
-- chunk: x середина, h полвысоты, r поворот, v, w, parts, off (места деталей), looks (какими кубиками осыпается), k сколько кубиков
-- shed: сколько кубиков ещё осыплется в полёте, long: кубики по всей длине (дерево), own: детали не из запаса
type Chunk = { shed: number, long: number?, own: boolean?, x: Vector3, h: number, r: CFrame, v: Vector3, w: Vector3, parts: { Part }, off: { CFrame }, looks: { any }, k: number, g: number, c: number, wait: number, hop: boolean, l: { any }?, open: boolean? }
type Group = { chunks: { Chunk }, lean: boolean, axis: Vector3, foot: Vector3, th: number, om: number, stop: number, t: number }
local groups: { Group } = {}

local lastPuff = 0
local alive = 0 -- сколько деталей сейчас в глыбах
local function scrap(c: Chunk) -- убрать детали глыбы
	if not c.own then alive -= #c.parts end
	for _, p in c.parts do if c.own then p:Destroy() else give(p) end end
	c.parts = {}
end
local lastHit = 0
local function crumble(c: Chunk, low: number?) -- low: на чём рассыпался
	local now = os.clock()
	if now - lastHit > 0.09 then lastHit = now noise(c.x, math.clamp(c.h / 20, 0.12, 0.5)) end
	local room = 1 - #cubes / Fall.MAXCUBES -- запас почти полон: глыба рассыпается на меньшее число кубиков
	local ground = c.h < 9 and c.g ~= math.huge and not c.long and under(c.x) or nil
	for _ = 1, math.ceil(c.k * math.clamp(room * 2.5, 0.15, 1)) do
		local d = wild(1)
		local at = c.x + V(d.X, d.Y * 0.8, d.Z) * c.h
		local L = c.long
		if L then at = c.x + c.r * V(d.X * c.h * 0.5, L * (rnd() - 0.5), d.Z * c.h * 0.5) end
		if low and at.Y < low + 0.6 then at = V(at.X, low + 0.6 + rnd() * c.h * 0.6, at.Z) end
		cube(at, c.looks[rnd(#c.looks)], c.v * V(0.35, -0.16, 0.35) + V(d.X * 17, 8 + rnd() * 22, d.Z * 17), 0.55 + rnd() * 0.65, 3 + rnd() * 4, c.l, false, ground)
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
	cube(at + d * c.h * 0.9, c.looks[rnd(#c.looks)], v + V(d.X * 9, 2 + rnd() * 8, d.Z * 9), 0.55 + rnd() * 0.6, 2.5 + rnd() * 3.5, c.l)
end

-- глыба налетела на постройку: нижний этаж, соседний дом, забор. Смотрим низ и бока, одной занятой точки мало
local function struck(c: Chunk): number?
	local l = c.l
	if not l then return nil end
	local h = c.h * 0.6
	local x, y, z = c.x.X, c.x.Y - c.h * 0.75, c.x.Z
	local n, top = 0, nil
	for i = 1, 5 do
		local px, pz = x + (i == 2 and h or i == 3 and -h or 0), z + (i == 4 and h or i == 5 and -h or 0)
		if solid(l, px, y, pz) then n += 1 top = y end
	end
	if n < 2 and solid(l, x, c.x.Y, z) then n = 2 top = c.x.Y end
	if n < 2 then c.open = true return nil end
	return c.open and top or nil
end

-- подготовка глыб всех обвалов вместе занимает не больше 5 мс за кадр
local work = 0
local function rest(t0: number): number
	work += os.clock() - t0
	while work > 0.005 do Run.Heartbeat:Wait() end
	return os.clock()
end

local bp: { BasePart }, bc: { CFrame } = {}, {}
Run.Heartbeat:Connect(function(dt)
	born, work = 0, 0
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
				if c.long and c.l and G.th > 0.35 then -- ствол лёг на крышу или стену
					for k = 0, 2 do
						local q = cf * V(0, c.long * (0.5 - k * 0.2), 0)
						if solid(c.l, q.X, q.Y, q.Z) then G.stop = 0 c.g = math.huge break end
					end
				end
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
					if c.g ~= math.huge then c.g = Ground.height(c.x.X, c.x.Z) end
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
			if now > c.c and c.g ~= math.huge then c.c = now + 0.15 c.g = Ground.height(c.x.X, c.x.Z) end
			if c.v.Y < -12 and not c.long then
				local low = struck(c)
				if low then
					crumble(c, low)
					table.remove(G.chunks, i)
					continue
				end
			end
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
			local was = c.x
			local step = c.v * dt
			c.x += step
			if now > c.c then c.c = now + 0.22 c.g = under(c.x) end
			local l = c.l
			if l then
				local low = c.s / 2
				local at = c.x
				local o = nil
				if step.Magnitude > 0.9 then at = was + step / 2 o = solid(l, at.X, at.Y - low, at.Z) end -- быстрый кубик не должен проскочить тонкую стену
				if not o then at = c.x o = solid(l, at.X, at.Y - low, at.Z) end
				if not o then c.free = true
				elseif c.free then
					local v = c.v
					if v.Y < 0 and not solid(l, at.X, was.Y - low + 0.05, at.Z) then -- упал на пол или крышу
						c.x = V(at.X, o.at.Y + floor(at.Y - low - o.at.Y) + 1.01 + low, at.Z)
						if v.Y > -9 then
							c.rest, c.on, c.c = true, true, now + 0.4
							local _, yaw = c.r:ToEulerAnglesYXZ()
							c.r = CFrame.Angles(0, yaw, 0)
						else
							c.v = V(v.X * 0.55, -v.Y * 0.32, v.Z * 0.55)
							c.w *= 0.6
						end
					else -- стена: отскочил назад и сыплется вдоль неё
						c.x = was
						if not solid(l, was.X, at.Y - low, at.Z) then c.v = V(-v.X * 0.35, v.Y * 0.8, v.Z * 0.7)
						elseif not solid(l, at.X, at.Y - low, was.Z) then c.v = V(v.X * 0.7, v.Y * 0.8, -v.Z * 0.35)
						else c.v = V(-v.X * 0.3, math.min(v.Y * 0.3, 0), -v.Z * 0.3) end
						c.w = wild(6)
					end
				end
			end
			local a = c.w.Magnitude * dt
			if a > 1e-5 then c.r = CFrame.fromAxisAngle(c.w.Unit, a) * c.r end
			local base = c.g + c.s / 2
			if c.x.Y < base then
				c.x = V(c.x.X, base, c.x.Z)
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
		elseif c.on and now > c.c then -- пол под кубиком обвалился: летит дальше
			c.c = now + 0.4
			if not solid(c.l :: any, c.x.X, c.x.Y - c.s / 2 - 0.3, c.x.Z) then c.rest, c.on, c.v = false, false, wild(2) end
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
	local l = around(pos, burn and 70 or 24)
	for _ = 1, cnt do
		local d = V(rnd() - 0.5, rnd() * 0.9 + 0.1, rnd() - 0.5) * 2
		cube(pos + d * r * 0.5, o.look[bag[rnd(#bag)]], (d + out * 0.8) * v * (0.35 + rnd() * 0.75), 0.5 + rnd() * 0.6, 3 + rnd() * 4, l)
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
		if alive > 1500 and b.n > 400 then k *= alive > 4000 and 4 or alive > 2500 and 3 or 2 end -- рушится целый квартал: глыбы крупнее, чтобы игра не дёргалась
		local body = k > 1 and Vox.coarse(b, k) or b
		local g = b.n < 90 and 16 or math.clamp(math.ceil((body.nx * body.ny * body.nz / (phone and 40 or 130)) ^ (1 / 3)), 3, 16)
		local lean = V(p.lean[1], 0, p.lean[2])
		local tall = b.ny > 14 and lean.Magnitude > 0.35
		local near = around(mid, math.max(size.X, size.Z) / 2 + 40)
		local chunks: { Chunk } = {}
		local tmp: { number } = {}
		local t0 = rest(os.clock())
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
						alive += 1
						if #looks < 12 then table.insert(looks, look) end
					end
					-- ракета раскидывает то, что рядом, остальное просто оседает
					local d = x - from
					local push = r >= 6 and math.max(0, 1 - d.Magnitude / (r * 3.4)) or 0
					local flat = V(d.X, 0, d.Z)
					flat = flat.Magnitude > 0.1 and flat.Unit or V(1, 0, 0)
					table.insert(chunks, {
						x = x, h = math.max(half.X, half.Y, half.Z), r = CFrame.identity,
						v = flat * (3 + 52 * push) + V(0, 58 * push * rnd(), 0) + wild(2.5), w = wild(0.7 + 3 * push),
						shed = away < 700 and rnd(0, phone and 1 or 4) or 0, parts = parts, off = off, looks = looks, k = 0, g = Ground.height(x.X, x.Z), c = 0,
						wait = push > 0.15 and 0 or gy * 0.05 + rnd() * 0.1, hop = rnd() < 0.22, l = near,
					})
					if os.clock() - t0 > 0.0015 then t0 = rest(t0) end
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
		noise(mid, math.clamp(b.n / 9000, 0.35, 1))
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
			local l = around(base, 40)
			for _ = 1, phone and 14 or 70 do
				local d = wild(1)
				cube(base + V(d.X * 5, 3 + d.Y * 3, d.Z * 5) * p.s, looks[rnd(3)], out * (6 + r * 2) + V(d.X * 26, 14 + rnd() * r * 4, d.Z * 26), 0.7 + rnd() * 1.1, 3 + rnd() * 3, l)
			end
			dust(base + V(0, 3, 0), V(8, 4, 8) * p.s, K.wood, 16, 8)
			return
		end
		local parts: { BasePart } = {}
		local rot = CFrame.Angles(0, p.rot, 0)
		local near = around(base, MH.Size[p.kind].Y * p.s + 10)
		Mesh.put(Mesh.whole(MH.name(p.kind, p.var, Map.white), false, nil, true), (rot + base) * CFrame.new(-K.c * p.s, 0, -K.c * p.s), p.s, home, parts, true)
		local tall = MH.Size[p.kind].Y * p.s
		local mid = base + V(0, tall * 0.45, 0)
		local off = {}
		for i, q in parts do off[i] = CFrame.new(-mid) * q.CFrame end
		table.insert(groups, {
			chunks = { {
				shed = phone and 4 or 26, long = tall * 0.85, own = true, x = mid, h = 7 * p.s, r = CFrame.identity, v = Vector3.zero, w = Vector3.zero,
				parts = parts, off = off, looks = looks, k = phone and 24 or 110, g = p.y, c = 0, wait = 0, hop = false, l = near,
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
	local l = around(pos, 50)
	for _ = 1, phone and 16 or math.min(90, 20 + r * 5) do
		local d = V(rnd() - 0.5, 0, rnd() - 0.5) * 2
		cube(pos + d * r * 0.5, rnd() < 0.6 and a or b, d * (14 + r * 2) + V(0, 26 + rnd() * (22 + r * 3), 0), 0.6 + rnd() * 0.9, 2.5 + rnd() * 3, l)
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
	local l = around(pos, 50)
	for _ = 1, phone and 5 or math.min(26, 5 + r * 2) do
		local w = V(rnd() - 0.5, rnd() * 0.9, rnd() - 0.5) * 2
		cube(pos, hot, w * (34 + r * 5), 0.22 + rnd() * 0.3, 0.8 + rnd() * 1.3, l, true)
	end
end

return Fall
