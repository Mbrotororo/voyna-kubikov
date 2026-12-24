--!native
-- Дым, огонь, пыль и туман: большие клубы, видные издалека. Клуб это картинка из tools/map/puff.py, повёрнутая к глазу,
-- она растёт, плывёт по ветру и тает. Обычные частицы Roblox не бывают крупнее 10 стадов, поэтому крупное делаем сами.
-- Здесь же взрыв целиком, пыль от обвала, пожары, дым из труб, далёкие столбы дыма, туман, позёмка, пыльные вихри, листья.
local Run = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local Ground = require(RS.Shared.Ground)
local Map = require(RS.Shared.Map)
local MH = require(RS.Shared.MapHomes)
local Vox = require(RS.Shared.Vox)
local View = require(script.Parent:WaitForChild("VoxView")) :: any
local Mesh = require(script.Parent:WaitForChild("MapMesh")) :: any
local Parts = require(RS.Shared.GunParts) :: any
local Fx = { order = 9 }

local V, C, rnd = Vector3.new, Color3.fromRGB, math.random
local phone = View.Phone
local MAX = phone and 70 or 280 -- клубов сразу
Fx.Wind = V(5, 0, 2)
local SMOKE, FIRE, DIRT, MIST = 0, 4, 6, 7 -- клетки картинки (дыма четыре вида, огня два)
-- Свои часы дыма и огня. Для проверки глазами их можно замедлить: число devSlow у workspace
local T = 0
local function clock(): number return T end
local function eye(): Vector3 return workspace.CurrentCamera.CFrame.Position end
local function span(a: number, b: number): number return a + (b - a) * rnd() end
local function any(up: number): Vector3 -- случайная сторона, up: насколько тянет вверх
	local a, y = rnd() * 6.283, rnd() * 2 - 1
	local q = math.sqrt(1 - y * y)
	return V(math.cos(a) * q, y + up, math.sin(a) * q).Unit
end

-- ---------- клубы ----------
-- s0, s1 размер в начале и в конце; ease: 1 растёт ровно, 3 рывком; a прозрачность в расцвете; inn, out когда проступает и когда тает (доли жизни)
-- glow: светится сам; foot: стоит низом на точке и не крутится
export type Look = {
	cell: number, s0: number, s1: number, life: number, c0: Color3, c1: Color3, a: number?, v: Vector3?, drag: number?, lift: number?, ease: number?,
	inn: number?, out: number?, wait: number?, glow: number?, foot: boolean?, spin: number?, wind: number?,
	low: number?, -- высота земли: клуб стелется по ней и не обрезается об неё
}
type Puff = { at: Attachment, g: BillboardGui, i: ImageLabel, q: Look, x: Vector3, v: Vector3, born: number, r: number, spin: number, on: boolean, tick: number }
local live: { Puff }, spare: { Puff } = {}, {}
local sheet: any = nil
local STOCK = { "rbxasset://textures/particles/smoke_main.dds", "rbxasset://textures/particles/explosion01_core_main.dds" }

local function fresh(): Puff
	local at = Instance.new("Attachment")
	at.Name = "Клуб"
	local g = Instance.new("BillboardGui")
	g.Adornee = at g.AlwaysOnTop = false g.ClipsDescendants = false g.ResetOnSpawn = false g.Active = false g.Enabled = false
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency = 1 i.BorderSizePixel = 0 i.Size = UDim2.fromScale(1, 1)
	i.Parent = g g.Parent = at at.Parent = workspace.Terrain
	return { at = at, g = g, i = i } :: any
end
local function hide(p: Puff)
	p.g.Enabled = false
	table.insert(spare, p)
end
function Fx.puff(x: Vector3, q: Look, weak: boolean?)
	if sheet == nil then return end
	local p: Puff
	if #live >= MAX then
		if weak then return end -- туман подождёт, взрыв нет
		p = table.remove(live, rnd(1, #live // 3 + 1)) :: Puff
		p.g.Enabled = false
	else p = table.remove(spare) or fresh() end
	p.q, p.x, p.v, p.born, p.on, p.tick = q, x, q.v or Vector3.zero, clock() + (q.wait or 0), false, 0
	p.r, p.spin = q.foot and 0 or rnd() * 360, q.foot and 0 or (rnd() - 0.5) * (q.spin or 24)
	local i = p.i
	if sheet then
		i.ImageContent = Content.fromObject(sheet)
		i.ImageRectSize = Vector2.new(254, 254)
		i.ImageRectOffset = Vector2.new(q.cell % 4 * 256 + 1, q.cell // 4 * 256 + 1)
	else i.Image = STOCK[(q.cell == 4 or q.cell == 5) and 2 or 1] end
	p.g.LightInfluence = q.glow and 0 or 1
	p.g.Brightness = q.glow or 1
	table.insert(live, p)
end

local function smooth(t: number): number return t * t * (3 - 2 * t) end
Run.Heartbeat:Connect(function(dt)
	dt *= workspace:GetAttribute("devSlow") or 1
	T += dt
	dt = math.min(dt, 0.05)
	local now = T
	for n = #live, 1, -1 do
		local p = live[n]
		local q = p.q
		local t = (now - p.born) / q.life
		if t < 0 then continue end
		if t >= 1 then
			live[n] = live[#live]
			live[#live] = nil
			hide(p)
			continue
		end
		local slow = math.exp(-(q.drag or 0.6) * dt)
		local v = p.v * slow + V(0, (q.lift or 0) * dt, 0)
		p.v = v
		p.x += (v + Fx.Wind * (q.wind or 0)) * dt
		p.tick += 1
		if p.on and q.life > 2.5 and p.tick % 3 ~= 0 then if not q.foot and not q.low then p.at.Position = p.x end continue end -- медленным хватает каждого третьего кадра
		local k = q.ease or 1
		local s = q.s0 + (q.s1 - q.s0) * (1 - (1 - t) ^ k)
		p.at.Position = q.foot and p.x + V(0, s * 0.5, 0) or q.low and V(p.x.X, math.max(p.x.Y, q.low + s * 0.36), p.x.Z) or p.x
		p.g.Size = UDim2.fromScale(s, s)
		p.g.StudsOffset = V(0, 0, (q.low or q.foot) and s * 0.4 or 0) -- ближе к глазу, чтобы земля не срезала низ по линейке
		local inn, out = q.inn or 0.06, q.out or 0.35
		local a = q.a or 0
		local vis = t < inn and t / inn or t > out and 1 - smooth((t - out) / (1 - out)) or 1
		p.i.ImageTransparency = 1 - (1 - a) * vis
		p.i.ImageColor3 = q.c0:Lerp(q.c1, math.min(1, t * 1.25))
		p.i.Rotation = p.r + p.spin * (now - p.born)
		if not p.on then p.on = true p.g.Enabled = true end
	end
end)

-- ---------- огненный шар ----------
-- Покадровая картинка настоящего взрыва (считает tools/gen/boom.py): два листа, 4 на 4 клетки, 32 кадра от вспышки до растаявшего дыма.
-- Соседние кадры плавно переходят один в другой. Кадры до HOT горят сами, дальше дым, на него падает свет карты.
type Ball = {
	at: Attachment, g: BillboardGui, a: ImageLabel, b: ImageLabel, x: Vector3, v: Vector3, born: number, s0: number, s1: number, hot: number, life: number,
	f0: number, f1: number, flip: boolean, wind: number, drag: number, bright: number, low: number, n: number,
}
local HOT = 17
local REEL = { "rbxassetid://" .. Parts.fx.boom1, "rbxassetid://" .. Parts.fx.boom2 }
local balls: { Ball }, idle: { Ball } = {}, {}
local function frame(i: ImageLabel, n: number, flip: boolean)
	local url = REEL[n // 16 + 1]
	if i.Image ~= url then i.Image = url end
	local c = n % 16
	i.ImageRectSize = Vector2.new(flip and -253 or 253, 253)
	i.ImageRectOffset = Vector2.new(c % 4 * 256 + (flip and 254 or 1), c // 4 * 256 + 1)
end
local function ball(): Ball
	local at = Instance.new("Attachment") at.Name = "Огонь"
	local g = Instance.new("BillboardGui")
	g.Adornee = at g.AlwaysOnTop = false g.ClipsDescendants = false g.ResetOnSpawn = false g.Active = false g.Enabled = false
	local function pic(z: number): ImageLabel
		local i = Instance.new("ImageLabel")
		i.BackgroundTransparency = 1 i.BorderSizePixel = 0 i.Size = UDim2.fromScale(1, 1) i.ZIndex = z i.Parent = g
		return i
	end
	local a, b = pic(1), pic(2)
	g.Parent = at at.Parent = workspace.Terrain
	return { at = at, g = g, a = a, b = b } :: any
end
-- s0, s1 размер клетки в начале и в конце; hot сколько секунд горит, life сколько живёт весь; f0, f1 какие кадры показать
type Reel = { s0: number, s1: number, hot: number, life: number, v: Vector3?, wait: number?, wind: number?, drag: number?, f0: number?, f1: number?, bright: number?, tilt: number?, near: number?, low: number?, weak: boolean? }
function Fx.film(x: Vector3, q: Reel)
	if #balls >= (q.weak and 60 or 100) then return end
	local p = table.remove(idle) or ball()
	p.x, p.v, p.born, p.s0, p.s1, p.hot, p.life = x, q.v or Vector3.zero, clock() + (q.wait or 0), q.s0, q.s1, q.hot, q.life
	p.f0, p.f1, p.flip, p.wind, p.drag, p.bright, p.low, p.n = q.f0 or 0, q.f1 or 31, rnd() < 0.5, q.wind or 0.6, q.drag or 3, q.bright or 2.2, q.low or -1e9, -1
	local r = (rnd() - 0.5) * 2 * (q.tilt or 28) -- свет на дыме падает сверху, поэтому сильно не крутим
	p.a.Rotation, p.b.Rotation = r, r
	p.g.StudsOffset = V(0, 0, q.near or 0)
	table.insert(balls, p)
end
local function films(dt: number, now: number)
	for i = #balls, 1, -1 do
		local p = balls[i]
		local t = now - p.born
		if t < 0 then continue end
		if t >= p.life then
			balls[i] = balls[#balls]
			balls[#balls] = nil
			p.g.Enabled = false
			table.insert(idle, p)
			continue
		end
		p.v *= math.exp(-p.drag * dt)
		p.x += (p.v + Fx.Wind * p.wind * math.min(1, t)) * dt
		local s = p.s0 + (p.s1 - p.s0) * (1 - (1 - t / p.life) ^ 3)
		p.at.Position = V(p.x.X, math.max(p.x.Y, p.low + s * 0.34), p.x.Z) -- низ шара не уходит в землю
		p.g.Size = UDim2.fromScale(s, s)
		if p.low > -1e8 then p.g.StudsOffset = V(0, 0, s * 0.35) end
		-- кадр: огонь идёт быстро, дым медленно
		local last = math.max(p.f0, math.min(HOT, p.f1))
		local f = t < p.hot and p.f0 + (last - p.f0) * (t / p.hot) ^ 0.85 or last + (p.f1 - last) * (t - p.hot) / math.max(p.life - p.hot, 0.01)
		local n = math.min(math.floor(f), 30)
		local u = math.clamp(f - n, 0, 1)
		if n ~= p.n then
			p.n = n
			frame(p.a, n, p.flip) frame(p.b, n + 1, p.flip)
			local cold = math.clamp((n - 11) / 7, 0, 1)
			p.g.LightInfluence = cold * 0.7 -- дым против солнца не должен быть угольно-чёрным
			p.g.Brightness = p.bright + (1.75 - p.bright) * cold
		end
		p.b.ImageTransparency = 1 - u
		p.a.ImageTransparency = n >= 26 and u or 0 -- плотные кадры не просвечивают, тающие сменяют друг друга ровно
		if not p.g.Enabled then p.g.Enabled = true end
	end
end
Run.Heartbeat:Connect(function(dt) if #balls > 0 then films(math.min(dt, 0.05) * (workspace:GetAttribute("devSlow") or 1), T) end end)

-- огонь взрыва целиком: большой шар и клубы поменьше, которые рвутся в стороны чуть позже. Один и тот же взрыв дважды не рисуем
local lastAt, lastT = Vector3.zero, 0
function Fx.fireball(pos: Vector3, r: number, far: boolean?)
	local now = os.clock()
	if now - lastT < 0.12 and (pos - lastAt).Magnitude < r + 2 then return end
	lastAt, lastT = pos, now
	local g = Ground.inside(pos) and -1e9 or Ground.height(pos.X, pos.Z)
	if pos.Y < g - 4 then g = -1e9 end
	local hot = 0.65 + math.min(r, 30) * 0.045
	local life = hot + 1.1 + math.min(r, 30) * 0.11
	Fx.film(pos + V(0, r * 0.35, 0), { s0 = r * 1.7, s1 = r * 4.6, hot = hot, life = life, v = V(0, r * 1.5, 0), drag = 1.6, near = r * 0.4, low = g })
	if far then return end
	for i = 1, r < 3 and 2 or r < 8 and 4 or 6 do
		local a = i * 2.4 + rnd() -- по кругу, чтобы рвало во все стороны, а не в одну
		local u = V(math.cos(a), span(0.1, 1.1), math.sin(a)).Unit
		local k = span(0.45, 0.75)
		Fx.film(pos + u * r * 0.9, {
			s0 = r * 0.7, s1 = r * 4.4 * k, hot = hot * span(0.6, 0.95), life = life * span(0.55, 0.85), v = u * r * span(4, 7.5), drag = 3, wait = i * 0.022, tilt = 40, low = g,
			bright = 1.9,
		})
	end
end

-- ---------- пожар на земле ----------
type Burn = { x: Vector3, s: number, till: number, f: number, k: number }
local burns: { Burn } = {}
function Fx.burn(pos: Vector3, size: number, life: number)
	if #burns >= (phone and 2 or 7) then table.remove(burns, 1) end
	table.insert(burns, { x = pos, s = size, till = os.clock() + life, f = 0, k = 0 })
end
local function flames(b: Burn, now: number)
	local left = math.clamp((b.till - now) / 4, 0.25, 1) -- к концу догорает
	local s = b.s * left
	if now > b.f then
		b.f = now + span(0.09, 0.16)
		local d = any(0)
Fx.film(b.x + V(d.X * s, s * 0.4, d.Z * s), {
			s0 = s * span(1, 1.6), s1 = s * span(1.7, 2.4), hot = span(0.4, 0.65), life = span(0.75, 1), v = V(0, s * span(2.2, 3.6), 0), drag = 0.5, f0 = 4, f1 = 19, wind = 0.5, tilt = 180, bright = 2, weak = true,
		})
	end
	if now > b.k then
		b.k = now + span(0.35, 0.6)
		Fx.puff(b.x + V(0, s * 1.6, 0), {
			cell = SMOKE + rnd(0, 3), s0 = s * 1.1, s1 = s * span(5, 7), life = span(4, 6.5), c0 = C(44, 39, 36), c1 = C(112, 107, 103),
			a = 0.3, v = V(0, s * 2.2, 0) + any(0) * s * 0.3, drag = 0.25, inn = 0.12, out = 0.25, wind = 1,
		}, true)
	end
end

-- ---------- взрыв ----------
function Fx.lamp(k: number): number return Ground.kind == "winter" and k * 0.2 or k end -- белый снег от сильной лампы превращается в молоко
local function sparks(pos: Vector3, r: number)
	local p = Instance.new("Part")
	p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Transparency = 1 p.Size = V(1, 1, 1) p.Position = pos
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/explosion01_implosion_main.dds"
	e.Orientation = Enum.ParticleOrientation.VelocityParallel
	e.Squash = NumberSequence.new(1.6)
	e.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, C(255, 236, 190)), ColorSequenceKeypoint.new(0.4, C(255, 160, 60)), ColorSequenceKeypoint.new(1, C(200, 50, 20)) })
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5 + r * 0.05), NumberSequenceKeypoint.new(1, 0.1) })
	e.Speed = NumberRange.new(r * 5, r * 13) e.Lifetime = NumberRange.new(0.5, 1.7)
	e.SpreadAngle = Vector2.new(85, 85) e.EmissionDirection = Enum.NormalId.Top
	e.Acceleration = V(0, -70, 0) e.Drag = 0.7
	e.LightEmission = 1 e.LightInfluence = 0 e.Brightness = 5 e.Enabled = false
	e.Parent = p p.Parent = workspace.Terrain
	e:Emit(math.ceil((phone and 1.5 or 5) * r + 8))
	task.delay(2, function() p:Destroy() end)
end
-- куски, за которыми тянется дымный хвост
local function comets(pos: Vector3, r: number, color: Color3)
	local list = {}
	for _ = 1, phone and 2 or math.min(8, 3 + r // 3) do
		local p = Instance.new("Part")
		p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
		p.Size = V(1, 1, 1) * span(0.5, 1.1) p.Color = color p.Material = Enum.Material.SmoothPlastic p.Position = pos
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = V(0, 0.6, 0), V(0, -0.6, 0)
		a.Parent, b.Parent = p, p
		local t = Instance.new("Trail")
		t.Attachment0, t.Attachment1, t.FaceCamera, t.LightInfluence = a, b, true, 1
		t.Texture = "rbxasset://textures/particles/smoke_main.dds" t.TextureMode = Enum.TextureMode.Static t.TextureLength = 6
		t.Color = ColorSequence.new(C(52, 46, 42), C(134, 126, 118)) t.Lifetime = 1.3 t.MinLength = 0.4
		t.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.5, 0.45), NumberSequenceKeypoint.new(1, 1) })
		t.WidthScale = NumberSequence.new(1, 3.4 + r * 0.25)
		t.Parent = p
		p.Parent = workspace.Terrain
		table.insert(list, { p = p, x = pos, v = any(0.9) * span(5, 9.5) * (r + 2) })
	end
	task.spawn(function()
		local t = 0
		while t < 2.6 do
			local dt = math.min(Run.Heartbeat:Wait(), 0.05)
			t += dt
			for _, b in list do
				if b.v == Vector3.zero then continue end
				b.v = b.v * math.exp(-0.5 * dt) - V(0, 74 * dt, 0)
				b.x += b.v * dt
				local g = Ground.height(b.x.X, b.x.Z)
				if b.x.Y < g and b.v.Y < 0 then b.x = V(b.x.X, g, b.x.Z) b.v = Vector3.zero end
				b.p.CFrame = CFrame.new(b.x) * CFrame.Angles(t * 9, t * 7, 0)
			end
		end
		for _, b in list do b.p:Destroy() end
	end)
end

function Fx.boom(pos: Vector3, r: number)
	local d = (eye() - pos).Magnitude
	if d > 7000 then return end
	local far = d > 1100 or phone
	local g = Ground.height(pos.X, pos.Z)
	local cave = Ground.inside(pos)
	local low = not cave and math.abs(pos.Y - g) < r * 1.4 + 3
	local paint = Ground.Paint[Ground.kind]
	local soil = paint.burn[2]:Lerp(paint.main[2], Ground.kind == "forest" and 0.25 or 0.6)
	-- вспышка
	Fx.puff(pos, { cell = MIST, s0 = r * 2.5, s1 = r * 6.5, life = 0.12, c0 = C(255, 240, 210), c1 = C(255, 180, 100), a = 0.25, glow = 3.5, ease = 3, inn = 0, out = 0.2 })
	local lamp = Instance.new("Attachment") lamp.Position = pos + V(0, 2, 0) lamp.Parent = workspace.Terrain
	local l = Instance.new("PointLight") l.Range = math.min(60, 16 + r * 6) l.Color = C(255, 172, 92) l.Shadows = false l.Parent = lamp
	local bright = Fx.lamp(2.6)
	l.Brightness = bright
	task.spawn(function()
		for i = 1, 12 do task.wait(0.04) l.Brightness = bright * (1 - i / 12) ^ 1.5 end
		lamp:Destroy()
	end)
	Fx.fireball(pos, r, far)
	-- дым: приходит, когда огонь уже догорает
	local late = 0.45 + math.min(r, 30) * 0.04
	local floor = low and g or -1e9
	for i = 1, far and 2 or math.min(6, math.ceil(2 + r * 0.25)) do
		local u = any(0.5)
		Fx.film(pos + u * r * 0.6, {
			s0 = r * 1.5, s1 = r * span(3.6, 5), hot = 0, life = span(3, 5) + r * 0.12, f0 = 21, v = u * r * span(1.2, 2.6) + V(0, r * 0.9, 0), drag = 1.5, wait = late + i * 0.07, wind = 0.8, tilt = 45, low = floor,
		})
	end
	if cave then return end
	-- столб, который ещё долго стоит над воронкой
	if r >= 5 then
		for i = 1, far and 3 or 5 do
			Fx.film(pos + V(span(-1, 1), 0.6, span(-1, 1)) * r * 0.5, {
				s0 = r * 1.2, s1 = r * span(3.8, 5.6), hot = 0, life = span(6, 9.5), f0 = 21, v = V(0, r * span(1.5, 2.3), 0), drag = 0.32, wait = late + 0.2 + i * 0.4, wind = 1, tilt = 45, low = floor, weak = true,
			})
		end
	end
	if low then
		local base = V(pos.X, g - 0.5, pos.Z)
		for i = 1, far and 1 or 3 do -- земля встаёт стеной и опадает
			Fx.puff(base + V(span(-0.6, 0.6), 0, span(-0.6, 0.6)) * r * (i - 1), {
				cell = DIRT, s0 = r * 1.4, s1 = r * span(4.2, 6), life = span(0.9, 1.5), c0 = soil:Lerp(C(120, 104, 86), 0.4), c1 = soil:Lerp(C(150, 136, 118), 0.4),
				ease = 3.4, inn = 0.03, out = 0.3, foot = true, a = 0.04,
			})
		end
		local n = far and 5 or math.min(18, 8 + r)
		for i = 1, n do -- пыльная волна по земле
			local a = i / n * 6.283 + span(-0.2, 0.2)
			local u = V(math.cos(a), 0, math.sin(a))
			Fx.puff(base + u * r * 0.8 + V(0, r * 0.35, 0), {
				cell = SMOKE + rnd(0, 3), s0 = r * 0.7, s1 = r * span(2, 3), life = span(1.6, 3.2), c0 = soil:Lerp(C(150, 136, 116), 0.5), c1 = soil:Lerp(C(196, 186, 170), 0.6),
				a = 0.32, low = g, v = u * r * span(4.5, 7), drag = 2.6, lift = 1, ease = 2.4, inn = 0.04, out = 0.15, wind = 0.8,
			})
		end
	end
	if d < 1100 then
		sparks(pos, r)
		comets(pos, r, soil)
		if r >= 6 and low and rnd() < 0.7 then Fx.burn(V(pos.X, Ground.under(pos.X, pos.Y + 2, pos.Z), pos.Z), math.min(3.2, r * 0.26), span(7, 13)) end
	end
end

-- пыль от обвала: катится по земле от стен. size: размер того, что рухнуло
function Fx.roll(foot: Vector3, size: Vector3, color: Color3, power: number)
	if (eye() - foot).Magnitude > 5000 then return end
	local n = math.ceil((phone and 5 or 14) * math.clamp(power, 0.4, 1.7))
	for i = 1, n do
		local a = i / n * 6.283 + span(-0.25, 0.25)
		local u = V(math.cos(a), 0, math.sin(a))
		local k = span(0.7, 1.15) * (0.7 + power * 0.5)
		Fx.puff(foot + V(u.X * size.X * 0.42, 3, u.Z * size.Z * 0.42), {
			cell = SMOKE + rnd(0, 3), s0 = 7 * k, s1 = 30 * k, life = span(3.6, 7), c0 = color, c1 = color:Lerp(C(214, 206, 194), 0.5),
			a = 0.16, v = u * span(16, 34) * k + V(0, span(2, 8), 0), drag = 1.25, lift = 0.6, ease = 2, inn = 0.08, out = 0.16, wait = rnd() * 0.35, wind = 0.8,
		})
	end
	for i = 1, math.ceil(n * 0.5) do -- и клубится вверх над грудой
		local d = any(0)
		Fx.puff(foot + V(d.X * size.X * 0.3, size.Y * span(0.15, 0.5), d.Z * size.Z * 0.3), {
			cell = SMOKE + rnd(0, 3), s0 = 10, s1 = span(26, 44) * (0.6 + power * 0.4), life = span(4.5, 8.5), c0 = color, c1 = color:Lerp(C(214, 206, 194), 0.5),
			a = 0.2, v = V(d.X * 6, span(5, 12), d.Z * 6), drag = 0.8, ease = 1.8, inn = 0.1, out = 0.2, wait = i * 0.09, wind = 1,
		}, true)
	end
end
-- один клуб пыли там, где глыба рассыпалась
function Fx.crumb(pos: Vector3, size: number, color: Color3)
	color = color:Lerp(C(128, 122, 114), 0.45) -- пыль всегда серее самой вещи
	Fx.puff(pos, {
		cell = SMOKE + rnd(0, 3), s0 = size * 0.8, s1 = size * span(2.2, 3.4), life = span(1.6, 3.2), c0 = color, c1 = color:Lerp(C(214, 206, 194), 0.45),
		a = 0.3, v = V(span(-6, 6), span(2, 6), span(-6, 6)), drag = 1.4, ease = 2.2, inn = 0.06, out = 0.18, wind = 0.8,
	}, true)
end

-- ---------- жизнь карты ----------
local AIR = {
	winter = { c = C(244, 248, 252), wind = V(7, 0, 3), fog = 0.72 },
	desert = { c = C(218, 190, 146), wind = V(9, 0, 3), fog = 0.76 },
	forest = { c = C(214, 222, 220), wind = V(4, 0, 2), fog = 0.8 },
	city = { c = C(206, 204, 198), wind = V(5, 0, 2), fog = 0.86 },
}
-- мелочь в воздухе вокруг камеры: листья в лесу, пылинки на свету
local function motes(kind: string): { ParticleEmitter }
	local p = Instance.new("Part")
	p.Name = "Воздух" p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Transparency = 1 p.Size = V(110, 40, 110)
	local list = {}
	local function emit(set: { [string]: any })
		local e = Instance.new("ParticleEmitter")
		for k, v in set do (e :: any)[k] = v end
		if phone then e.Rate *= 0.4 end
		e.Parent = p
		table.insert(list, e)
	end
	emit({
		Texture = "rbxasset://textures/particles/explosion01_implosion_main.dds", Size = NumberSequence.new(0.09, 0.05), Rate = 34, Lifetime = NumberRange.new(4, 8), Speed = NumberRange.new(0.3, 1.4),
		SpreadAngle = Vector2.new(180, 180), LightInfluence = 1, Color = ColorSequence.new(kind == "desert" and C(255, 224, 170) or C(255, 246, 220)),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.35), NumberSequenceKeypoint.new(1, 1) }),
	})
	if kind == "forest" or kind == "city" then
		for _, c in { C(150, 142, 62), C(104, 112, 52), C(150, 98, 48) } do
			emit({
				Texture = "rbxasset://textures/particles/SquareParticle.png", Size = NumberSequence.new(0.12, 0.07), Rate = 5, Lifetime = NumberRange.new(6, 10), Speed = NumberRange.new(1, 3),
				EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(50, 50), Acceleration = V(1.2, -0.5, 0.6), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-160, 160),
				LightInfluence = 1, Color = ColorSequence.new(c), Drag = 0.4,
			})
		end
	end
	p.Parent = workspace.Terrain
	Run.Heartbeat:Connect(function() p.Position = eye() + V(0, 8, 0) end)
	return list
end

local function live_on(kind: string)
	local A = AIR[kind]
	Fx.Wind = A.wind
	sheet = Mesh.picture("puff", function() task.wait() end)
	local air = motes(kind)
	-- трубы
	local pipes: { any } = {}
	for _, it in Map.Items do
		local s = MH.Smoke[MH.name(it.kind, it.var, Map.white)]
		if s and it.seed % 5 < 3 then table.insert(pipes, { id = it.id, x = Map.spot(it, s[1], s[2], s[3]), s = s, rot = it.rot, t = 0, d = 0 }) end
	end
	-- далёкие пожары за холмами
	local fires: { any } = {}
	local R = Random.new(#Map.Items * 7 + 3)
	for i = 1, phone and 1 or 3 do
		for _ = 1, 40 do
			local a, d = i * 2.1 + R:NextNumber(-0.5, 0.5), R:NextNumber(2600, 5200)
			local x, z = math.cos(a) * d, math.sin(a) * d
			if (kind == "city" or Ground.free(x, z, 60)) and Ground.height(x, z) > Ground.LEVEL + 8 then table.insert(fires, { x = V(x, Ground.height(x, z), z), t = 0 }) break end
		end
	end
	Fx.Fires = fires
	local told = 0
	local gust, devil, dx, dt0, dv = 0, os.clock() + 12, Vector3.zero, 0, Vector3.zero
	while true do
		task.wait(0.06)
		local now, e = os.clock(), eye()
		if now > told then told = now + 1 workspace:SetAttribute("fxPuffs", #live) end
		local cave = Ground.inside(e)
		for _, m in air do m.Enabled = not cave and eye().Y < 2500 end -- выше ангар главного меню
		for i = #burns, 1, -1 do
			local b = burns[i]
			if now > b.till then table.remove(burns, i) elseif (b.x - e).Magnitude < 1400 then flames(b, now) end
		end
		if cave then continue end
		local count = 0
		for _, p in pipes do
			p.d = (p.x - e).Magnitude
			if p.d > (phone and 260 or 750) or now < p.t or count > 6 then continue end
			count += 1
			p.t = now + span(0.7, 1.1)
			local o = View.Objs[p.id]
			if o and o.b and o.changed then -- трубу снесли: дыма нет
				local at = p.x - o.at
				if Vox.get(o.b, math.floor(at.X), math.floor(at.Y) - 4, math.floor(at.Z)) == 0 then p.t = math.huge continue end
			end
			Fx.puff(p.x, {
				cell = SMOKE + rnd(0, 3), s0 = 2.4, s1 = span(13, 19), life = span(6, 9), c0 = C(150, 146, 142), c1 = C(214, 214, 214), a = 0.42,
				v = V(span(-0.6, 0.6), span(6, 8), span(-0.6, 0.6)), drag = 0.22, inn = 0.08, out = 0.15, wind = 0.75,
			}, true)
		end
		for _, f in fires do
			local d = (f.x - e).Magnitude
			if d < 420 and #burns < 6 and not f.on then f.on = true Fx.burn(f.x, 3, 1e6) elseif d > 600 then f.on = false end
			if now < f.t then continue end
			f.t = now + 1.15
			local k = math.min(0.55, d / 9000) -- вдали тонет в дымке
			local far = A.c:Lerp(C(150, 160, 172), 0.5)
			Fx.puff(f.x + V(span(-6, 6), 8, span(-6, 6)), {
				cell = SMOKE + rnd(0, 3), s0 = 22, s1 = span(130, 190), life = span(16, 21), c0 = C(38, 34, 32):Lerp(far, k), c1 = C(104, 101, 100):Lerp(far, k), a = 0.1,
				v = V(span(-1.5, 1.5), span(21, 27), span(-1.5, 1.5)), drag = 0.07, inn = 0.05, out = 0.3, wind = 1.5, spin = 9,
			}, true)
		end
		-- туман в низинах, позёмка, летучий песок
		if now > gust and e.Y - Ground.height(e.X, e.Z) < 260 then
			gust = now + (phone and 2.4 or 0.8)
			local a, d = rnd() * 6.283, span(110, 430)
			local x, z = e.X + math.cos(a) * d, e.Z + math.sin(a) * d
			local h = Ground.height(x, z)
			if kind == "forest" then
				local s = span(70, 120)
				local hollow = (Ground.height(x + 60, z) + Ground.height(x - 60, z) + Ground.height(x, z + 60) + Ground.height(x, z - 60)) / 4 - h
				if hollow > 1.5 or h < Ground.LEVEL + 26 then
					Fx.puff(V(x, h + s * 0.2, z), { cell = MIST, s0 = s * 0.8, s1 = s * 1.3, life = span(12, 18), c0 = A.c, c1 = A.c, a = A.fog, v = Vector3.zero, inn = 0.3, out = 0.55, wind = 0.35, spin = 5 }, true)
				end
			else
				local s = span(26, 54)
				Fx.puff(V(x, h + s * 0.22, z), { cell = MIST, s0 = s * 0.6, s1 = s * 1.7, life = span(4, 7), c0 = A.c, c1 = A.c, a = A.fog, v = A.wind * span(0.8, 2), drag = 0.1, inn = 0.25, out = 0.45, wind = 1, spin = 16 }, true)
			end
		end
		-- пыльный вихрь
		if kind == "desert" and now > devil then
			if dt0 == 0 then
				dt0 = now
				local a, d = rnd() * 6.283, span(180, 480)
				dx, dv = V(e.X + math.cos(a) * d, 0, e.Z + math.sin(a) * d), any(0) * V(9, 0, 9) + A.wind
			end
			local t = now - dt0
			dx += dv * 0.06
			if t > 13 then devil, dt0 = now + span(20, 50), 0
			elseif Ground.free(dx.X, dx.Z, 4) then
				local y = rnd() ^ 1.4 * 74 * math.min(1, t / 3, (13 - t) / 2)
				local a = now * 5 + y * 0.12
				local q = 2.5 + y * 0.13
				Fx.puff(V(dx.X + math.cos(a) * q, Ground.height(dx.X, dx.Z) + y + 2, dx.Z + math.sin(a) * q), {
					cell = SMOKE + rnd(0, 3), s0 = 5 + y * 0.16, s1 = 11 + y * 0.3, life = 1.3, c0 = C(196, 162, 114), c1 = C(222, 194, 150), a = 0.5,
					v = V(-math.sin(a) * 20, 9, math.cos(a) * 20) + dv, drag = 0.9, inn = 0.2, out = 0.4, spin = 160,
				}, true)
			end
		end
	end
end

function Fx.start()
	Map.ready()
	task.spawn(function() -- листы огня нужны в памяти до первого взрыва
		local d = {}
		for _, u in REEL do local q = Instance.new("Decal") q.Texture = u table.insert(d, q) end
		pcall(function() game:GetService("ContentProvider"):PreloadAsync(d) end)
	end)
	task.spawn(live_on, Map.kind) -- запуск не должен ждать: за нами включаются остальные
end

return Fx
