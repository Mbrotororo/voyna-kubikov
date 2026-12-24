--!native
-- Осыпание и взрывы. Всё, что отвалилось или сломалось (кусок дома, дерево, камень), рассыпается на кубики размером с клетку стены:
-- отдельно летящих больших глыб и плит нет. Кубик появляется там, где была его клетка, летит, бьётся о стены и землю,
-- подпрыгивает, ложится и тает. Высокий кусок и дерево сначала кренятся целиком, с них сыплются кубики.
-- Всё считаем сами, физика Roblox не нужна: кубики не застревают и не дёргаются, сотни деталей двигаются одним вызовом.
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
Fall.MAXCUBES = phone and 450 or 6000 -- кубики в воздухе и на земле
local PIECE = phone and 260 or 2200 -- столько кубиков самое большее показывает один отвалившийся кусок
Fall.FAR = phone and 900 or 2600 -- дальше этого обвал видно только по пыли
local GRAV, CUBEGRAV = 92, 78
local floor = math.floor
Fall.heard = nil :: ((Vector3, number) -> ())? -- сюда звук подключает GunSound: место и сила обвала (0..1)
local function noise(pos: Vector3, k: number) if Fall.heard then Fall.heard(pos, k) end end

local function under(p: Vector3): number return Ground.under(p.X, p.Y, p.Z) end
local function eye(): Vector3 return workspace.CurrentCamera.CFrame.Position end
local function wild(k: number): Vector3 return V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5) * 2 * k end
-- сколько секунд кубик лежит, пока не растает: рядом с игроком долго, вдали недолго. Кончился запас: первыми уходят самые старые
local function lasts(pos: Vector3): number
	local d = (eye() - pos).Magnitude
	if phone or d > 700 then return 3 + rnd() * 4 end
	return d < 260 and 24 + rnd() * 16 or 10 + rnd() * 8
end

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
			if now - built < 0.2 then continue end
			built = now
			b = View.body(o)
		end
		if buffer.readu8(b.v, floor(qx) + b.nx * (floor(qz) + b.nz * floor(qy))) ~= 0 then return o end
	end
	return nil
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
-- din: при первом ударе о землю стучит и пылит
type Cube = { p: Part, s: number, x: Vector3, v: Vector3, r: CFrame, w: Vector3, g: number, c: number, t: number, rest: boolean, ember: boolean, l: { any }?, free: boolean, on: boolean, look: any, din: boolean }
local cubes: { Cube } = {}
local spare: { Cube } = {} -- запас: детали уже в мире, стоят далеко под картой, чтобы появление стоило дёшево
local PARK = CFrame.new(0, -6000, 0)
local born = 0 -- сколько кубиков появилось за этот кадр
local BIRTH = phone and 60 or 320
-- Двигать деталь дорого. Поэтому в полёте держим около FLY кубиков: пока их мало, из куска вылетают все его кубики,
-- когда много, только часть, а остальное уходит пылью
local FLY = phone and 250 or 1100
local aloft = 0 -- сколько кубиков сейчас летит
Fall.Live = function(): number return #cubes end
local function room(): number return math.clamp((FLY * 1.5 - aloft) / FLY, 0, 1) end

-- новый кубик на месте pos. Скорость, поворот и срок жизни ставит тот, кто позвал
local function make(pos: Vector3, look: any, size: number, l: { any }?): Cube
	born += 1
	aloft += 1
	local c: Cube
	if #cubes < Fall.MAXCUBES then
		c = table.remove(spare) :: any
		if not c then
			local p = Instance.new("Part")
			p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
			p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
			p.CFrame = PARK
			p.Parent = home
			c = { p = p, s = 0 } :: any
		end
		table.insert(cubes, c)
	else -- запас кончился: из трёх случайных берём тот, что раньше растает
		c = cubes[rnd(#cubes)]
		for _ = 1, 2 do local q = cubes[rnd(#cubes)] if q.t < c.t then c = q end end
	end
	local p = c.p
	if c.s ~= size then p.Size = V(size, size, size) end
	if c.look ~= look or c.ember then c.look = look View.paint(p, look) end
	c.s, c.x, c.v, c.w = size, pos, Vector3.zero, wild(9)
	c.r = CFrame.identity
	c.g, c.c, c.t = -1e9, 0, math.huge
	c.rest, c.ember, c.l, c.free, c.on, c.din = false, false, l, false, false, false
	return c
end
local function retire(i: number) -- кубик растаял: деталь в запас, место в списке занимает последний
	local c = cubes[i]
	local n = #cubes
	cubes[i] = cubes[n]
	cubes[n] = nil
	if #spare < 7000 then c.p.CFrame = PARK table.insert(spare, c) else c.p:Destroy() end
end
-- кубик, который сразу летит. ground: высота земли, если она уже известна
local function cube(pos: Vector3, look: any, vel: Vector3, size: number, life: number, l: { any }?, ember: boolean?, ground: number?)
	if born >= BIRTH or aloft > FLY * 2 then return end -- рушится сразу много: лишние кубики никто не заметит, а рывок заметит
	local c = make(pos, look, size, l)
	local now = os.clock()
	c.v = vel
	c.r = CFrame.Angles(rnd() * 6, rnd() * 6, rnd() * 6)
	c.g, c.c = ground or under(pos), now + 0.15 + rnd() * 0.1
	c.t, c.ember = now + life, ember == true
	c.p.CFrame = c.r + pos
end

-- ---------- кусок дома ----------
-- Отвалившийся кусок нарисован немногими деталями с сеткой кубиков и поделен на блоки. Блок в свой срок превращается
-- в кубики. Дом оседает (sink): падает вниз и рассыпается снизу, где касается земли. Высокий кусок кренится (lean) и
-- рассыпается у земли. Рушится сразу квартал: двигать всё дорого, куски стоят и рассыпаются волной снизу вверх.
-- cells: клетки блока, которые станут кубиками; off: где стоит каждая деталь блока; t: когда рассыпаться; y0: низ блока над низом куска
type Block = { parts: { Part }, off: { CFrame }, cells: { number }, t: number, mid: Vector3, y0: number }
type Piece = {
	b: Vox.Body, at: Vector3, mid: Vector3, look: { any }, near: { any }?, blocks: { Block }, from: Vector3, r: number, thin: boolean, long: number, soil: { [number]: number },
	sink: boolean, fell: number, vy: number, gap: number, -- сколько пролетел, скорость, сколько пустоты было под куском
	lean: boolean, down: boolean, axis: Vector3, foot: Vector3, th: number, om: number, stop: number, top: { Vector3 },
}
local pieces: { Piece } = {}
local queue = 0 -- сколько блоков всех кусков ждёт своей очереди
local lastPuff, lastHit = 0, 0
local TAN = Color3.fromRGB(196, 186, 170)
local pool: { Part } = {}
local drawn = 0 -- сколько деталей сейчас в кусках
local function take(): Part
	drawn += 1
	local p = table.remove(pool)
	if p then return p end
	p = Instance.new("Part")
	p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false
	p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	p.CFrame = PARK
	p.Parent = home
	return p
end
local function give(p: Part) -- деталь остаётся в мире, но уезжает под карту: вернуть её дешевле, чем создать
	drawn -= 1
	if #pool < 4000 then p.CFrame = PARK table.insert(pool, p) else p:Destroy() end
end
local leaning = 0 -- сколько кусков сейчас кренится целиком
local moving = 0 -- сколько деталей кусков сейчас двигается
local MOVE = phone and 250 or 1000 -- больше двигать нельзя: просядут кадры
local dims: { [any]: any } = {}
local function dim(look: any): any -- тот же цвет без свечения
	local d = dims[look]
	if not d then d = { c = look.c:Lerp(Color3.new(0, 0, 0), 0.45), m = Enum.Material.SmoothPlastic, v = "Cube1" } dims[look] = d end
	return d
end

-- клетка i куска становится кубиком. T: где кусок сейчас, w: как он вращается (нет: осел и ударился о землю), kick: разброс скорости
local function drop(P: Piece, i: number, T: CFrame?, w: Vector3?, kick: number, din: boolean)
	local b = P.b
	local nx = b.nx
	local A = nx * b.nz
	local q = i % A
	local x, y, z = q % nx, i // A, q // nx
	local pos = P.at + V(x + 0.5, y + 0.5, z + 0.5)
	local size = P.thin and 0.96 + rnd() * 0.22 or 0.96 -- показана только часть клеток: кубики чуть разные, чтобы не было видно решётки
	local look = P.look[buffer.readu8(b.v, i)]
	local soil = P.soil
	local gk = x // 4 + 4096 * (z // 4) -- высота земли: одна проба на 4 стада
	local c: Cube
	if T and not w then
		pos = T * pos
		local g = soil[gk]
		if not g then g = Ground.height(pos.X, pos.Z) soil[gk] = g end
		if pos.Y < g + 0.5 then pos = V(pos.X, g + 0.5, pos.Z) end
		c = make(pos, look, size, P.near)
		c.v = V(pos.X - P.mid.X, 0, pos.Z - P.mid.Z) * (0.55 * rnd()) + wild(kick) + V(0, rnd() * 12, 0) -- удар раскидывает в стороны
		c.g = g
	elseif T then
		pos = T * pos
		c = make(pos, look, size, P.near)
		c.r = T.Rotation
		c.v = (w :: Vector3):Cross(pos - P.foot) * 0.9 + wild(kick)
		c.g = Ground.height(pos.X, pos.Z)
	else
		c = make(pos, look, size, P.near)
		-- ракета раскидывает то, что рядом, остальное просто осыпается
		local from, r, mid = P.from, P.r, P.mid
		local d = pos - from
		local push = r >= 6 and math.max(0, 1 - d.Magnitude / (r * 3.4)) or 0
		local flat = V(d.X, 0, d.Z)
		flat = flat.Magnitude > 0.1 and flat.Unit or V(1, 0, 0)
		c.v = flat * (2 + 52 * push) + V(0, 58 * push * rnd(), 0) + V(pos.X - mid.X, 0, pos.Z - mid.Z) * (0.25 * rnd()) + wild(kick)
		local g = soil[gk]
		if not g then g = Ground.height(pos.X, pos.Z) soil[gk] = g end
		c.g = g
	end
	local now = os.clock()
	c.t, c.c, c.din = now + P.long * (0.7 + rnd() * 0.6), now + 0.15 + rnd() * 0.1, din
	c.p.CFrame = c.r + pos
end
-- блок превращается в кубики
local function shatter(P: Piece, B: Block, T: CFrame?, w: Vector3?)
	for _, q in B.parts do give(q) end
	queue -= 1
	local cells = B.cells
	local n = #cells
	local m = math.min(floor(n * room() + rnd()), BIRTH - born)
	local now = os.clock()
	if m < n and now - lastPuff > 0.06 then -- что не стало кубиками, ушло пылью
		lastPuff = now
		Fx.crumb(T and T * B.mid or B.mid, 5 + rnd() * 5, TAN)
	end
	if m <= 0 then return end
	local step = n / m
	for j = 0, m - 1 do drop(P, cells[1 + floor(j * step)], T, w, T and (w and 4 or 7) or 3, j % 3 == 0) end
end

-- ---------- дерево и камень ----------
-- У деревьев и камней своих кубиков нет, только сетка. Один раз на модель раскладываем её грани по клеткам в один стад:
-- x, y, z середина клетки в стадах модели, m материал грани (0 листва)
type Shape = { n: number, x: { number }, y: { number }, z: { number }, m: { number } }
-- parts, off: детали дерева и где они стояли; tip: верхушка; spot: где модель в мире; shed: сколько кубиков ещё осыплется на лету
-- цвета кубиков: soft листва и хвоя, hard ствол или камень
type Tint = { soft: { any }, hard: { any } }
local C3 = Color3.fromRGB
local TINT: { [string]: { { Color3 } } } = {
	snowfir = { { C3(50, 62, 56), C3(66, 80, 72), C3(40, 50, 46), C3(212, 222, 230) }, { C3(92, 70, 52), C3(74, 56, 42) } },
	fir = { { C3(48, 86, 54), C3(38, 68, 44), C3(62, 104, 64) }, { C3(92, 70, 52), C3(74, 56, 42) } },
	pine = { { C3(62, 96, 56), C3(48, 78, 46), C3(80, 114, 66) }, { C3(150, 98, 64), C3(120, 78, 52) } },
	birch = { { C3(128, 158, 66), C3(104, 134, 54), C3(156, 178, 84) }, { C3(214, 210, 200), C3(62, 58, 54), C3(198, 194, 184) } },
	oak = { { C3(86, 116, 48), C3(68, 94, 40), C3(108, 136, 58) }, { C3(92, 70, 52), C3(74, 56, 42) } },
}
local tints: { [string]: Tint } = {}
local function tint(kind: string): Tint
	local t = tints[kind]
	if t then return t end
	local K = Props.Kinds[kind]
	local list = TINT[kind]
	if not list then
		local black, white = Color3.new(0, 0, 0), Color3.new(1, 1, 1)
		list = { { K.leaf, K.leaf:Lerp(black, 0.22), K.leaf:Lerp(white, 0.12) }, { K.wood, K.wood:Lerp(black, 0.22) } }
		if K.mat ~= "wood" then list[2][3] = K.leaf end
	end
	t = { soft = {}, hard = {} }
	for i, c in list[1] do t.soft[i] = { c = c, m = Enum.Material.SmoothPlastic, v = "Cube1" } end
	for i, c in list[2] do t.hard[i] = { c = c, m = Enum.Material.SmoothPlastic, v = "Cube1" } end
	tints[kind] = t
	return t
end
type Tree = { parts: { BasePart }, off: { CFrame }, axis: Vector3, foot: Vector3, tip: Vector3, th: number, om: number, stop: number, l: { any }?, sh: Shape, spot: CFrame, s: number, looks: Tint, want: number, shed: number }
local trees: { Tree } = {}

-- подготовка всех обвалов вместе занимает не больше 5 мс за кадр
local work = 0
local function rest(t0: number): number
	work += os.clock() - t0
	while work > 0.005 do Run.Heartbeat:Wait() end
	return os.clock()
end

local shapes: { [string]: any } = {}
local function shape(name: string): Shape
	local s = shapes[name]
	while s == true do task.wait() s = shapes[name] end -- уже считается в другом потоке
	if s then return s end
	shapes[name] = true
	local out: Shape = { n = 0, x = {}, y = {}, z = {}, m = {} }
	local seen: { [number]: boolean } = {}
	local n = 0
	local ok, list = pcall(MH.groups, name, false)
	local t0 = rest(os.clock())
	if ok then
		for _, g in list :: { any } do
			local leafy = MH.SLOT[g.slot] == "leaves"
			local X, Y, Z, P, M = g.x, g.y, g.z, g.p, g.m
			for t = 1, g.nt do
				local va = g.a[t] + 1
				local a, b, c = P[va] + 1, P[g.b[t] + 1] + 1, P[g.c[t] + 1] + 1
				local ax, ay, az = X[a], Y[a], Z[a]
				local ux, uy, uz = X[b] - ax, Y[b] - ay, Z[b] - az
				local wx, wy, wz = X[c] - ax, Y[c] - ay, Z[c] - az
				local len = math.max(math.abs(ux) + math.abs(uy) + math.abs(uz), math.abs(wx) + math.abs(wy) + math.abs(wz))
				local k = math.clamp(math.ceil(len / 0.9), 1, 40)
				local m = leafy and 0 or M[va]
				for i = 0, k do
					for j = 0, k - i do
						local fx, fy, fz = floor(ax + (ux * i + wx * j) / k), floor(ay + (uy * i + wy * j) / k), floor(az + (uz * i + wz * j) / k)
						local key = fx + 128 + 512 * (fz + 128 + 512 * (fy + 64))
						if not seen[key] then
							seen[key] = true
							n += 1
							out.x[n], out.y[n], out.z[n], out.m[n] = fx + 0.5, fy + 0.5, fz + 0.5, m
						end
					end
				end
				if t % 16 == 0 and os.clock() - t0 > 0.0015 then t0 = rest(t0) end
			end
		end
	end
	out.n = n
	shapes[name] = out
	return out
end

-- Модель рассыпается кубиками по своим клеткам. T: где модель в мире, s: её масштаб, want: сколько кубиков, vel: скорость кубика в точке.
-- Зовут из своего потока: если кубиков за кадр уже много, ждёт следующего
local function scatter(sh: Shape, T: CFrame, s: number, looks: Tint, want: number, near: { any }?, vel: (Vector3) -> Vector3)
	local n = sh.n
	if n == 0 or want < 1 then return end
	local step = math.max(1, n / want)
	local size = math.clamp(s, 0.75, 1.15) * 0.96
	local rot = T.Rotation
	local long = lasts(T.Position)
	local X, Y, Z, M = sh.x, sh.y, sh.z, sh.m
	local i = 1 + rnd() * (step - 1)
	while i <= n do
		while born >= BIRTH do Run.Heartbeat:Wait() end
		local j = floor(i)
		local pos = T * (V(X[j], Y[j], Z[j]) * s)
		local list = M[j] == 0 and looks.soft or looks.hard
		local c = make(pos, list[rnd(#list)], size, near)
		local now = os.clock()
		c.r = rot
		c.v = vel(pos)
		c.g, c.c, c.t = Ground.height(pos.X, pos.Z), now + 0.15 + rnd() * 0.1, now + long * (0.6 + rnd() * 0.5)
		c.p.CFrame = rot + pos
		i += step
	end
end

local bp: { BasePart }, bc: { CFrame } = {}, {}
local frame = 0
Run.Heartbeat:Connect(function(dt)
	born, work = 0, 0
	frame += 1
	dt = math.min(dt, 0.05)
	local now = os.clock()
	local n = 0
	moving = 0
	-- куски домов
	for pi = #pieces, 1, -1 do
		local P = pieces[pi]
		local blocks = P.blocks
		local T: CFrame?, w: Vector3? = nil, nil
		if P.lean then -- валится целиком вокруг подрубленного края
			P.om += dt * (0.55 + 2.6 * math.sin(math.min(P.th, 1.5)))
			P.th += P.om * dt
			local foot = P.foot
			local turn = CFrame.new(foot) * CFrame.fromAxisAngle(P.axis, P.th) * CFrame.new(-foot)
			local spin = P.axis * P.om
			T, w = turn, spin
			if not P.down then
				local hit = P.th > P.stop
				if not hit and P.near and P.th > 0.15 then -- верх упёрся в соседний дом
					for _, q in P.top do
						local at = turn * q
						if solid(P.near, at.X, at.Y, at.Z) then hit = true break end
					end
				end
				if hit then
					P.down = true
					for _, B in blocks do B.t = 0 end
				elseif P.th > 0.12 then -- на лету с него срываются кубики
					for _ = 1, math.ceil(dt * 60 * (1 + P.th * 6) * room()) do
						if born >= BIRTH then break end
						local i = table.remove(blocks[rnd(#blocks)].cells)
						if i then drop(P, i, turn, spin, 7, false) end
					end
				end
			end
		end
		if P.sink then
			P.vy += GRAV * 0.8 * dt
			P.fell += P.vy * dt
			T = CFrame.new(0, -P.fell, 0)
		end
		for bi = #blocks, 1, -1 do
			local B = blocks[bi]
			local late = now >= B.t
			if not late and not (P.sink and P.fell - P.gap >= B.y0) then continue end
			if born > BIRTH * 0.7 and room() > 0 then break end -- остальные в следующем кадре
			if P.sink and late and P.fell < 4 then shatter(P, B, nil, nil) else shatter(P, B, T, w) end -- late: раскидало взрывом, до земли не долетел
			blocks[bi] = blocks[#blocks]
			blocks[#blocks] = nil
		end
		if #blocks == 0 then
			if P.lean then leaning -= 1 end
			table.remove(pieces, pi)
		elseif T then
			for _, B in blocks do
				local off = B.off
				for i, q in B.parts do n += 1 bp[n] = q bc[n] = T * off[i] end
			end
			moving = n
		end
	end
	-- деревья: валится целиком, с него сыплются кубики, у земли всё дерево рассыпается на кубики
	for ti = #trees, 1, -1 do
		local G = trees[ti]
		G.om += dt * (0.55 + 2.6 * math.sin(math.min(G.th, 1.5)))
		G.th += G.om * dt
		local foot = G.foot
		local T = CFrame.new(foot) * CFrame.fromAxisAngle(G.axis, G.th) * CFrame.new(-foot)
		local spin = G.axis * G.om
		local down = G.th > G.stop
		if not down and G.l and G.th > 0.35 then -- ствол лёг на крышу или стену
			for k = 0, 2 do
				local q = T * G.tip:Lerp(foot, k * 0.25)
				if solid(G.l, q.X, q.Y, q.Z) then down = true break end
			end
		end
		if down then
			for _, q in G.parts do q:Destroy() end
			task.spawn(scatter, G.sh, T * G.spot, G.s, G.looks, G.want, G.l, function(pos: Vector3): Vector3
				local d = wild(1)
				return spin:Cross(pos - foot) * 0.22 + V(d.X * 9, 3 + rnd() * 13, d.Z * 9)
			end)
			if now - lastHit > 0.09 then lastHit = now noise(T * G.tip:Lerp(foot, 0.5), 0.3) end
			trees[ti] = trees[#trees]
			trees[#trees] = nil
			continue
		end
		local sh = G.sh
		if G.th > 0.25 and G.shed > 0 and sh.n > 0 and rnd() < dt * 30 then
			G.shed -= 1
			local j = rnd(sh.n)
			local pos = T * (G.spot * (V(sh.x[j], sh.y[j], sh.z[j]) * G.s))
			local list = sh.m[j] == 0 and G.looks.soft or G.looks.hard
			cube(pos, list[rnd(#list)], spin:Cross(pos - foot) * 0.6 + wild(5), 0.7 + rnd() * 0.3, lasts(pos) * 0.6, G.l)
		end
		local off = G.off
		for i, q in G.parts do n += 1 bp[n] = q bc[n] = T * off[i] end
	end
	-- кубики
	local slow = math.exp(-0.45 * dt)
	local fly = 0
	for i = #cubes, 1, -1 do
		local c = cubes[i]
		if not c.rest then
			fly += 1
			c.v = V(c.v.X * slow, math.max(c.v.Y - CUBEGRAV * dt, -70), c.v.Z * slow)
			local was = c.x
			local step = c.v * dt
			c.x += step
			if now > c.c then c.c = now + 0.22 c.g = under(c.x) end
			local l = c.l
			local far = step.Magnitude
			if l and ((i + frame) % 2 == 0 or far > 0.5) then -- медленный кубик сверяется со стенами через кадр
				local low = c.s / 2
				local at = c.x
				local o = nil
				if far > 0.9 then at = was + step / 2 o = solid(l, at.X, at.Y - low, at.Z) end -- быстрый кубик не должен проскочить тонкую стену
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
				if c.din then -- кусок дома долетел до земли: стук и клуб пыли, не чаще нескольких раз в секунду
					c.din = false
					if now - lastHit > 0.11 then lastHit = now noise(c.x, 0.12 + rnd() * 0.2) end
					if now - lastPuff > 0.07 then lastPuff = now Fx.crumb(c.x, 4 + rnd() * 5, c.look.c:Lerp(Color3.fromRGB(176, 166, 150), 0.65)) end
				end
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
			if c.s < 0.12 then retire(i)
			else c.p.Size = V(c.s, c.s, c.s) end
		elseif c.ember and rnd() < 0.05 then c.p.Color = Color3.fromRGB(255, 90 + rnd(110), 40) end
	end
	aloft = fly
	if frame % 20 == 0 and workspace:GetAttribute("fallDbg") then workspace:SetAttribute("fallStat", string.format("летит %d, всего %d, деталей кусков %d, кусков %d, блоков ждёт %d", fly, #cubes, drawn, #pieces, queue)) end
	for i = n + 1, #bp do bp[i] = nil bc[i] = nil end
	if n > 0 then workspace:BulkMoveTo(bp, bc, Enum.BulkMoveMode.FireCFrameChanged) end
end)

-- ---------- выросла куча обломков ----------
-- o: тело кучи (VoxView). Кубики, что лежали на земле на её месте, теперь лежат на ней; те, что ещё летят, будут об неё биться
function Fall.cover(o: any)
	local a, s, b = o.at, o.size, o.b
	if not b then return end
	local A = b.nx * b.nz
	local told: { [any]: boolean } = {}
	local now = os.clock()
	for _, c in cubes do
		local x = c.x
		local qx, qz = x.X - a.X, x.Z - a.Z
		if qx < 0 or qz < 0 or qx >= s.X or qz >= s.Z or x.Y < a.Y - 3 or x.Y > a.Y + s.Y + 80 then continue end
		local l = c.l
		if not l then l = {} c.l = l end
		if not told[l] then told[l] = true if not table.find(l, o) then table.insert(l, o) end end
		c.free = true
		if not c.rest or c.on then continue end
		local col = floor(qx) + b.nx * floor(qz)
		for y = b.ny - 1, 0, -1 do
			if buffer.readu8(b.v, col + A * y) ~= 0 then
				c.x = V(x.X, a.Y + y + 1.01 + c.s / 2, x.Z)
				c.on, c.c = true, now + 0.4 + rnd() * 0.4
				c.p.CFrame = c.r + c.x
				break
			end
		end
	end
end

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
	-- вылетает то, что выбито: кувалда и пуля выбивают по кубику, снаряд сотни
	local cnt = burn and math.min(260, 24 + h.n // 3) or math.clamp(h.n, 3, 40)
	if phone or d0 > 900 then cnt = cnt // 3 elseif d0 > 350 then cnt = cnt * 2 // 3 end
	cnt = math.ceil(cnt * math.max(0.12, room())) -- в воздухе уже тесно: кубиков меньше
	local v = burn and 40 + r * 3.4 or 17
	local l = around(pos, burn and 70 or 24)
	local long = lasts(pos)
	for _ = 1, cnt do
		local d = V(rnd() - 0.5, rnd() * 0.9 + 0.1, rnd() - 0.5) * 2
		cube(pos + d * r * 0.5, o.look[bag[rnd(#bag)]], (d + out * 0.8) * v * (0.35 + rnd() * 0.75), 0.7 + rnd() * 0.3, long * (0.7 + rnd() * 0.6), l)
	end
	local tint = o.look[bag[1]].c:Lerp(Color3.fromRGB(180, 170, 154), 0.6)
	if burn and h.n > 30 then for _ = 1, phone and 1 or 3 do Fx.crumb(pos + wild(1) * r * 0.6 + out * r * 0.5, r * 1.7, tint) end
	else dust(pos, Vector3.one * r, tint, 5, 2.6) end
end

-- ---------- оторванный кусок ----------
-- Кусок рисуется деталями с сеткой кубиков и блок за блоком рассыпается на кубики (см. «кусок дома» выше).
-- done вызывается, когда кусок нарисован и дом можно перерисовать без него
function Fall.piece(o: any, p: Vox.Piece, from: Vector3, r: number, done: () -> ())
	local b = p.body
	local at = o.at + V(p.x, p.y, p.z)
	local size = V(b.nx, b.ny, b.nz)
	local mid = at + size / 2
	local away = (eye() - mid).Magnitude
	if away > Fall.FAR then
		done()
		if b.n > 1500 then Fx.roll(V(mid.X, at.Y, mid.Z), size, TAN, 0.8) end
		return
	end
	task.spawn(function()
		local nx, ny, nz, v = b.nx, b.ny, b.nz, b.v
		local A = nx * nz
		local looks = o.look
		local near = around(mid, math.max(size.X, size.Z) / 2 + 40)
		local lean = V(p.lean[1], 0, p.lean[2])
		-- кренится целиком один кусок за раз: каждую его деталь надо двигать каждый кадр
		local tall = ny > 14 and lean.Magnitude > 0.35 and leaning == 0
		if tall then leaning += 1 end
		local t0 = rest(os.clock())
		-- 1. рисунок куска. У очень большого клетки рисунка крупнее, но сетка кубиков на материале остаётся мелкой
		local k = b.n > 40000 and 3 or b.n > 7000 and 2 or 1
		if (phone or away > 700) and b.n > 1500 then k *= 2 end
		if (queue > 250 or drawn > 2500) and b.n > 400 then k = math.max(k, drawn > 5000 and 4 or 2) end -- рушится квартал
		if tall and b.n > 1500 then k = math.max(k, b.n > 12000 and 3 or 2) end
		k = math.min(k, 4)
		local body = k > 1 and Vox.coarse(b, k) or b
		t0 = rest(t0)
		local gy = math.clamp(math.ceil(body.ny / 14), 2, 8) -- высота блока: по блокам идёт волна снизу вверх
		local by: { [number]: Block } = {}
		local list: { Block } = {}
		local tmp: { number } = {}
		local shadow = away < 400
		for cy = 0, (body.ny - 1) // gy do
			for cz = 0, (body.nz - 1) // 16 do
				for cx = 0, (body.nx - 1) // 16 do
					local cnt = Vox.box(body, cx * 16, cy * gy, cz * 16, 16, gy, 16, tmp)
					if cnt == 0 then continue end
					local lo = V(cx * 16, cy * gy, cz * 16)
					local hi = V(math.min(cx * 16 + 16, body.nx), math.min(cy * gy + gy, body.ny), math.min(cz * 16 + 16, body.nz))
					local B: Block = { parts = table.create(cnt // 7), off = table.create(cnt // 7), cells = {}, t = 0, mid = at + (lo + hi) * (k / 2), y0 = cy * gy * k }
					for i = 1, cnt, 7 do
						local s = V(tmp[i + 3], tmp[i + 4], tmp[i + 5]) * k
						local q = take()
						q.Size = s
						q.CastShadow = shadow
						local m = tmp[i + 6]
						local look = looks[m]
						if k > 1 and m % 64 >= 17 and m % 64 <= 19 then look = dim(look) end -- крупная клетка не светится: огонёк в ней был один
						View.paint(q, look)
						local f = CFrame.new(at + V(tmp[i], tmp[i + 1], tmp[i + 2]) * k + s / 2)
						q.CFrame = f
						table.insert(B.parts, q) table.insert(B.off, f)
					end
					by[cx + 256 * (cz + 256 * cy)] = B
					table.insert(list, B)
					if os.clock() - t0 > 0.0015 then t0 = rest(t0) end
				end
			end
		end
		-- 2. клетки, которые станут кубиками: маленький кусок весь, от большого то, что снаружи, и не больше PIECE. Далеко и когда рушится квартал, меньше
		local want = math.min(b.n, PIECE) * (away < 300 and 1 or away < 700 and 0.6 or away < 1300 and 0.35 or 0.2)
		want = math.max(math.min(b.n, 12), floor(want * math.clamp(1.4 - queue / 600, 0.25, 1)))
		local pick: { number } = table.create(want)
		local seen = 0
		local whole = want >= b.n
		for y = 0, ny - 1 do
			for z = 0, nz - 1 do
				local row = nx * (z + nz * y)
				for x = 0, nx - 1 do
					local i = row + x
					if buffer.readu8(v, i) == 0 then continue end
					if not whole and x > 0 and x < nx - 1 and z > 0 and z < nz - 1 and y > 0 and y < ny - 1
						and buffer.readu8(v, i - 1) ~= 0 and buffer.readu8(v, i + 1) ~= 0 and buffer.readu8(v, i - nx) ~= 0 and buffer.readu8(v, i + nx) ~= 0
						and buffer.readu8(v, i - A) ~= 0 and buffer.readu8(v, i + A) ~= 0 then continue end -- клетка в толще, её не видно
					seen += 1
					if seen <= want then pick[seen] = i
					else local j = rnd(seen) if j <= want then pick[j] = i end end
				end
			end
			if os.clock() - t0 > 0.0015 then t0 = rest(t0) end
		end
		local W, H = 16 * k, gy * k
		for _, i in pick do
			local q = i % A
			local B = by[(q % nx) // W + 256 * ((q // nx) // W + 256 * ((i // A) // H))]
			if B then table.insert(B.cells, i) end
		end
		done()
		if #list == 0 then
			if tall then leaning -= 1 end
			return
		end
		queue += #list
		local now = os.clock()
		local P: Piece = {
			b = b, at = at, mid = mid, look = looks, near = near, blocks = list, from = from, r = r, thin = seen > want * 1.5, long = lasts(mid), soil = {},
			sink = false, fell = 0, vy = 0, gap = math.min(p.y, r * 0.8),
			lean = false, down = false, axis = Vector3.yAxis, foot = mid, th = 0, om = 0, stop = 0.7, top = {},
		}
		if tall then
			local l = lean.Unit
			P.lean = true
			P.axis = Vector3.yAxis:Cross(l)
			P.foot = V(mid.X, at.Y, mid.Z) + l * (math.abs(l.X) * nx + math.abs(l.Z) * nz) * 0.4
			P.om = r >= 8 and 0.45 or 0.15
			table.sort(list, function(a, c) return a.mid.Y > c.mid.Y end)
			for i, B in list do
				B.t = math.huge
				if i <= 3 then P.top[i] = B.mid end -- по трём верхним блокам узнаём, что кусок упёрся в соседний дом
			end
		else
			local parts = 0
			for _, B in list do parts += #B.parts end
			P.sink = moving + parts <= MOVE
			if P.sink then
				moving += parts
				P.vy = 6
				table.sort(list, function(a, c) return a.y0 > c.y0 end) -- перебираем с конца: первыми рассыпаются нижние
			end
			local wave = math.min(0.9, ny * 0.012) * (1 + math.min(1.5, queue / 500)) -- за сколько секунд волна доходит до верха куска
			for _, B in list do
				local push = r >= 6 and math.max(0, 1 - (B.mid - from).Magnitude / (r * 3.4)) or 0
				B.t = now + (push > 0.15 and 0 or P.sink and 9 or (B.mid.Y - at.Y) / ny * wave + rnd() * 0.1)
			end
		end
		table.insert(pieces, P)
		if b.n < 400 then return end
		noise(mid, math.clamp(b.n / 9000, 0.35, 1))
		dust(V(mid.X, at.Y + 2, mid.Z), V(size.X, 3, size.Z), TAN, math.min(40, 14 + b.n // 250), 10)
		task.wait(0.6)
		local foot = V(mid.X, 0, mid.Z) + lean * size.Y * 0.4
		Fx.roll(V(foot.X, math.min(at.Y, under(V(foot.X, at.Y + 4, foot.Z))), foot.Z), size, TAN, math.clamp(b.n / 7000, 0.35, 1.8))
		Fall.shake(mid, math.min(1, b.n / 14000))
	end)
end

-- ---------- дерево падает, камень разлетается ----------
-- Всё рассыпается кубиками по своей форме. Камень и дерево под взрывом сразу; дерево, которое свалил танк, сначала падает
function Fall.tree(p: any, from: Vector3, r: number)
	local base = V(p.x, p.y, p.z)
	local away = (eye() - base).Magnitude
	if away > (phone and 500 or 1300) then return end
	task.spawn(function()
		local K = Props.Kinds[p.kind]
		local wood = K.mat == "wood"
		local name = MH.name(p.kind, p.var, Map.white)
		local sh = shape(name)
		local out = V(p.x - from.X, 0, p.z - from.Z)
		out = out.Magnitude > 0.1 and out.Unit or V(1, 0, 0)
		local looks = tint(p.kind)
		local spot = (CFrame.Angles(0, p.rot, 0) + base) * CFrame.new(-K.c * p.s, 0, -K.c * p.s)
		local tall = MH.Size[p.kind].Y * p.s
		local near = around(base, tall + 10)
		local want = (wood and 320 or 420) * (phone and 0.2 or away < 300 and 1 or away < 700 and 0.5 or 0.25) * math.max(0.25, room())
		if not wood or r >= 5 then
			scatter(sh, spot, p.s, looks, want, near, function(pos: Vector3): Vector3
				local push = math.max(0, 1 - (pos - from).Magnitude / (r * 3.4 + 12))
				local d = wild(1)
				return out * (5 + r * 2) * (0.4 + push) + V(d.X * 16, 6 + rnd() * (10 + r * 3) * (0.3 + push), d.Z * 16)
			end)
			dust(base + V(0, wood and tall * 0.5 or 3, 0), V(8, wood and 10 or 4, 8) * p.s, wood and K.leaf or K.wood, 16, 8)
			return
		end
		local parts: { BasePart } = {}
		Mesh.put(Mesh.whole(name, false, nil, true), spot, p.s, home, parts, true)
		local off = {}
		for i, q in parts do off[i] = q.CFrame end
		table.insert(trees, {
			parts = parts, off = off, axis = Vector3.yAxis:Cross(out), foot = base, tip = base + V(0, tall * 0.85, 0), th = 0, om = math.min(0.25 + r * 0.06, 1), stop = 1.5,
			l = near, sh = sh, spot = spot, s = p.s, looks = looks, want = want, shed = phone and 4 or 40,
		})
		task.wait(0.3)
		dust(base + V(0, tall * 0.6, 0), V(8, 10, 8), K.leaf, 12, 5) -- сыплется листва или снег
	end)
end

-- ---------- взрыв раскидывает то, что лежало ----------
-- pos: место на земле, R: радиус. Лежащие кубики подлетают и разлетаются, те, под которыми теперь воронка, падают в неё
function Fall.toss(pos: Vector3, R: number)
	local far = R * 2.3
	local left = FLY * 1.4 - aloft
	local now = os.clock()
	for _, c in cubes do
		if not c.rest then continue end
		local d = c.x - pos
		local q = d.Magnitude
		if q > far or math.abs(d.Y) > R then continue end
		c.g = under(c.x)
		if left <= 0 then -- в воздухе уже тесно: просто лёг ниже
			if not c.on and c.x.Y - c.s / 2 > c.g + 0.2 then c.x = V(c.x.X, c.g + c.s / 2, c.x.Z) c.p.CFrame = c.r + c.x end
			continue
		end
		left -= 1
		aloft += 1
		local k = 1 - q / far
		local flat = V(d.X, 0, d.Z)
		flat = flat.Magnitude > 0.1 and flat.Unit or V(1, 0, 0)
		c.rest, c.on, c.free = false, false, false
		c.v = flat * (6 + 48 * k * rnd()) + V(0, 10 + 62 * k * (0.3 + rnd() * 0.7), 0) + wild(5)
		c.w = wild(12)
		c.c, c.t = now + 0.2 + rnd() * 0.1, math.max(c.t, now + 6 + rnd() * 6)
	end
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
		cube(pos + d * r * 0.5, rnd() < 0.6 and a or b, d * (14 + r * 2) + V(0, 26 + rnd() * (22 + r * 3), 0), 0.55 + rnd() * 0.5, lasts(pos) * (0.4 + rnd() * 0.4), l)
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
	Fall.toss(pos, r)
	-- раскалённые кубики
	local hot = { c = Color3.fromRGB(255, 160, 60), m = Enum.Material.Neon }
	local l = around(pos, 50)
	for _ = 1, phone and 5 or math.min(26, 5 + r * 2) do
		local w = V(rnd() - 0.5, rnd() * 0.9, rnd() - 0.5) * 2
		cube(pos, hot, w * (34 + r * 5), 0.22 + rnd() * 0.3, 0.8 + rnd() * 1.3, l, true)
	end
end

return Fall
