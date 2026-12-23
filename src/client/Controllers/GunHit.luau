-- Попадания пуль и малых снарядов: из точки разлетаются кубики цвета земли или стены (мир из кубиков, решение 1DEX1), следом пыль, искры, щепки и выбоина.
-- Картинки рисует tools/gen/hits.py. Калибр: 1 винтовка и 7,62; 2 крупный пулемёт 12,7; 3 пушка 20-30 мм; 4 танковая болванка.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Ground = require(RS.Shared.Ground)
local Parts = require(RS.Shared.GunParts)
local Snd = require(script.Parent.GunSound)
local Hit = {}
local V, C3, V2, NR, CS = Vector3.new, Color3.fromRGB, Vector2.new, NumberRange.new, ColorSequence.new
local cam = workspace.CurrentCamera
local function img(n) return "rbxassetid://" .. string.format("%d", Parts.fx[n] or 0) end
local function seq(...) local t, r = { ... }, {} for i = 1, #t, 2 do table.insert(r, NumberSequenceKeypoint.new(t[i], t[i + 1])) end return NumberSequence.new(r) end
local PAR, FRONT = Enum.ParticleOrientation.VelocityParallel, Enum.NormalId.Front
local FAR = CFrame.new(0, -5000, 0)
-- сколько стадов в высоту выброс, сколько точек в запасе (каждая живёт, пока не осядет пыль), сколько метров видно
local CAL = { { h = 2.6, n = 40, see = 350, scar = 0 }, { h = 7.5, n = 44, see = 1200, scar = 1.7 }, { h = 13, n = 34, see = 1600, scar = 3.2 }, { h = 21, n = 8, see = 2000, scar = 6 } }
local GRAV = V(0, -46, 0)
local home: Instance

local function part(size)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency, p.Size, p.CFrame = true, false, false, false, false, 1, size, FAR
	p.Parent = home
	return p
end
local function emit(a, d)
	local e = Instance.new("ParticleEmitter")
	e.Enabled, e.LightInfluence, e.EmissionDirection = false, 1, FRONT
	for k, v in d do e[k] = v end
	e.Parent = a
	return e
end
local function ring(n, make) local t, i = {}, 0 return function() i = i % n + 1 if not t[i] then t[i] = make() end return t[i] end end

local function make(k: number)
	local h = CAL[k].h
	local p = part(V(0.1, 0.1, 0.1))
	local a = Instance.new("Attachment") a.Parent = p -- вперёд: от поверхности
	local q = h ^ 0.5
	local s: any = { p = p }
	-- столб земли: картинка растёт и сразу поднимается, поэтому низ стоит на месте
	local jet = { Size = seq(0, h * 0.12, 0.18, h * 0.72, 0.5, h, 1, h * 1.12), Transparency = seq(0, 0, 0.35, 0.08, 0.7, 0.5, 1, 1), Lifetime = NR(0.34 + h * 0.022, 0.5 + h * 0.034), Speed = NR(h * 1.9, h * 2.7), SpreadAngle = V2(9, 9), Drag = 4.4, Acceleration = V(0, -h * 0.9, 0), Orientation = PAR, Rotation = NR(-7, 7) }
	jet.Texture = img("dirt1") s.jet1 = emit(a, jet)
	jet.Texture = img("dirt2") jet.SpreadAngle = V2(20, 20) s.jet2 = emit(a, jet)
	-- клубы пыли: остаются висеть и сносятся ветром
	local dust = { Size = seq(0, h * 0.16, 0.2, h * 0.48, 1, h * 1.05), Transparency = seq(0, 0.5, 0.12, 0.34, 0.5, 0.68, 1, 1), Lifetime = NR(0.7 + q * 0.22, 1.1 + q * 0.62), Speed = NR(h * 0.5, h * 1.5), SpreadAngle = V2(46, 46), Drag = 4.5, Acceleration = V(1.1, 0.7, 0.4), Rotation = NR(0, 360), RotSpeed = NR(-26, 26) }
	dust.Texture = img("puff1") s.dust1 = emit(a, dust)
	dust.Texture = img("puff2") s.dust2 = emit(a, dust)
	-- металл: длинные искры, вспышка, серый дымок
	s.spark = emit(a, { Texture = img("streak"), Color = CS(C3(255, 240, 200), C3(255, 128, 36)), Size = seq(0, 0.32 * q ^ 0.7, 1, 0.05), Squash = NumberSequence.new(1.1), Lifetime = NR(0.1, 0.24 + q * 0.09), Speed = NR(22 * q ^ 0.5, 62 * q ^ 0.6), SpreadAngle = V2(52, 52), Acceleration = GRAV, Drag = 1.5, LightEmission = 1, LightInfluence = 0, Brightness = 7, Orientation = PAR })
	s.flash = emit(a, { Texture = img("glow"), Color = CS(C3(255, 226, 170)), Size = seq(0, h * 0.42, 1, h * 0.12), Transparency = seq(0, 0.1, 1, 1), Lifetime = NR(0.05, 0.09), Speed = NR(0, 0.1), LightEmission = 1, LightInfluence = 0, Brightness = 6 })
	-- дерево: щепки
	s.chip = emit(a, { Texture = img("streak"), Size = seq(0, 0.2 * q ^ 0.7, 1, 0.14 * q ^ 0.7), Squash = NumberSequence.new(0.7), Lifetime = NR(0.5, 1.1), Speed = NR(8, 13 * q ^ 0.6), SpreadAngle = V2(42, 42), Acceleration = GRAV, Rotation = NR(0, 360), RotSpeed = NR(-700, 700) })
	if k >= 3 then -- разрывной: короткий огонь и тёмный дым
		s.fire = emit(a, { Texture = img("flash2"), Size = seq(0, h * 0.2, 1, h * 0.44), Transparency = seq(0, 0, 1, 1), Lifetime = NR(0.06, 0.11), Speed = NR(1, 4), SpreadAngle = V2(180, 180), Rotation = NR(0, 360), LightEmission = 1, LightInfluence = 0, Brightness = 5 })
		s.black = emit(a, { Texture = img("puff1"), Color = CS(C3(58, 54, 50), C3(112, 106, 98)), Size = seq(0, h * 0.14, 1, h * 0.66), Transparency = seq(0, 0.3, 1, 1), Lifetime = NR(0.7, 1.5), Speed = NR(h * 0.4, h * 1.1), SpreadAngle = V2(60, 60), Drag = 4, Acceleration = V(1, 3, 0), Rotation = NR(0, 360), RotSpeed = NR(-30, 30) })
	end
	return s
end
local spot, scar = {}, nil
for k, c in CAL do spot[k] = ring(c.n, function() return make(k) end) end
scar = ring(90, function() local p = part(V(1, 1, 0.02)) local d = Instance.new("Decal") d.Face = FRONT d.Texture = img("scar") d.Parent = p return { p = p, d = d, k = 0 } end)

-- ---------- кубики ----------
local CUBE = { { n = 5, a = 0.2, b = 0.38, v = 17 }, { n = 10, a = 0.34, b = 0.82, v = 28 }, { n = 16, a = 0.45, b = 1.1, v = 38 }, { n = 30, a = 0.6, b = 1.6, v = 48 } } -- сколько, размер от и до, скорость
local MAXC, G = 520, 58
local free: { Part }, live: { any } = {}, {}
local made = 0
local function cube(pos: Vector3, vel: Vector3, size: number, c: Color3, mat: Enum.Material)
	local p = table.remove(free)
	if not p then
		if made >= MAXC then local q = table.remove(live, 1) if not q then return end p = q.p
		else made += 1 p = part(V(1, 1, 1)) p.Transparency = 0 p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth end
	end
	p.Size = V(size, size, size) p.Color = c p.Material = mat
	table.insert(live, { p = p, pos = pos, v = vel, r = CFrame.fromOrientation(math.random() * 6, math.random() * 6, 0), w = V(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 34, t = 0, T = 1.5 + math.random() * 1.3, s = size, hit = 0 })
end
local list, cfs = {}, {}
local function step(dt: number)
	if #live == 0 then return end
	dt = math.min(dt, 0.05)
	table.clear(list) table.clear(cfs)
	local k = 1
	for i = 1, #live do
		local q = live[i]
		q.t += dt
		if q.t >= q.T then q.p.CFrame = FAR table.insert(free, q.p) continue end
		if q.hit < 3 then
			q.v -= V(0, G * dt, 0)
			q.pos += q.v * dt
			q.r *= CFrame.fromEulerAnglesXYZ(q.w.X * dt, q.w.Y * dt, q.w.Z * dt)
			if q.v.Y < 0 then
				local h = Ground.height(q.pos.X, q.pos.Z) + q.s * 0.45
				if q.pos.Y <= h then -- подпрыгнул и покатился, на третий раз лёг
					q.hit += 1
					q.pos = V(q.pos.X, h, q.pos.Z)
					q.v = V(q.v.X * 0.55, -q.v.Y * 0.36, q.v.Z * 0.55) q.w *= 0.5
					if q.hit == 3 then local _, y = q.r:ToOrientation() q.r = CFrame.Angles(0, y, 0) q.T = math.max(q.T, q.t + 0.7) end
				end
			end
		end
		local left = q.T - q.t
		if left < 0.3 then local z = math.max(q.s * left / 0.3, 0.02) q.p.Size = V(z, z, z) end
		live[k] = q
		list[k], cfs[k] = q.p, CFrame.new(q.pos) * q.r
		k += 1
	end
	for i = #live, k, -1 do live[i] = nil end
	workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end
-- разлёт: out куда в основном, wide насколько в стороны
local function scatter(cal: number, pos: Vector3, out: Vector3, wide: number, c: Color3, mat, k: number)
	local q = CUBE[cal]
	for _ = 1, math.ceil(q.n * k) do
		local d = (out + V(math.random() - 0.5, math.random() - 0.3, math.random() - 0.5) * wide).Unit
		local z = q.a + (q.b - q.a) * math.random() ^ 1.7
		local f = 0.72 + math.random() * 0.4
		cube(pos + out * z, d * q.v * (0.35 + math.random() * 0.75), z, Color3.new(math.min(c.R * f, 1), math.min(c.G * f, 1), math.min(c.B * f, 1)), mat)
	end
end

local WOOD = { [Enum.Material.Wood] = true, [Enum.Material.WoodPlanks] = true }
local lights = 0
local function light(p, h)
	if lights > 5 then return end
	lights += 1
	local l = Instance.new("PointLight") l.Color = C3(255, 190, 110) l.Range = h * 2.2 l.Brightness = 5 l.Parent = p
	task.delay(0.07, function() l:Destroy() lights -= 1 end)
end
local function tone(c: Color3, k: number): Color3 return Color3.new(math.min(c.R * k, 1), math.min(c.G * k, 1), math.min(c.B * k, 1)) end

-- kind: "ground" земля, "metal", "wood", "stone"; c цвет поверхности; cal калибр 1-4; fire: разрывной
function Hit.at(kind: string, pos: Vector3, n: Vector3, dir: Vector3, c: Color3, cal: number, fire: boolean?, mat: Enum.Material?)
	local C = CAL[cal]
	local far = (pos - cam.CFrame.Position).Magnitude / 3.57
	if far > C.see then return end
	local near = far < 160 and 1 or far < 420 and 0.5 or 0 -- издалека мелочь не видно
	local s = spot[cal]()
	local back = dir - 2 * dir:Dot(n) * n -- куда отскочило бы
	local out = kind == "metal" and (n + back * 0.8).Unit or kind == "ground" and (n * 1.5 + V(0, 0.7, 0) - V(dir.X, 0, dir.Z) * 0.28).Unit or (n + back * 0.35).Unit
	s.p.CFrame = CFrame.lookAt(pos + n * 0.04, pos + out)
	if kind == "metal" then
		s.spark:Emit(({ 9, 20, 30, 60 })[cal]) s.flash:Emit(1)
		s.dust1.Color = CS(C3(112, 112, 116)) s.dust1:Emit(cal > 1 and 2 or 1)
		if near > 0 then scatter(cal, pos, out, 1, c, Enum.Material.Metal, 0.4 * near) end
	else
		local g = kind == "ground" and math.max(c.R, c.G, c.B) < 0.86 -- земля в выбросе темнее, снег остаётся белым
		s.jet1.Color = CS(tone(c, g and 0.58 or 0.8), tone(c, g and 0.8 or 0.95)) s.jet2.Color = CS(tone(c, g and 0.72 or 0.9), tone(c, 0.92))
		s.dust1.Color = CS(tone(c, g and 0.86 or 1), tone(c, 1.06)) s.dust2.Color = CS(tone(c, 0.96), tone(c, 1.1))
		if kind == "wood" then
			s.chip.Color = CS(tone(c, 1.5):Lerp(C3(214, 176, 120), 0.4)) s.chip:Emit(math.ceil(({ 5, 12, 18, 40 })[cal] * math.max(near, 0.4))) s.dust1:Emit(1)
			if cal > 1 then s.jet2:Emit(1) end
			if near > 0 then scatter(cal, pos, out, 1.1, c, mat or Enum.Material.Wood, 0.7 * near) end
		else
			if near > 0 then scatter(cal, pos, out, kind == "ground" and 1.25 or 1, tone(c, kind == "ground" and 1.12 or 1), Enum.Material.SmoothPlastic, near) end
			s.jet1:Emit(1) if cal > 1 then s.jet2:Emit(1) end
			s.dust1:Emit(cal > 1 and 2 or 1) if cal > 1 then s.dust2:Emit(cal > 2 and 3 or 2) end
			if kind == "stone" and near > 0 and math.random() < 0.4 then s.spark:Emit(3 * cal) end
		end
	end
	if fire and s.fire then s.fire:Emit(2) s.black:Emit(3) light(s.p, C.h) end
	-- выбоина на земле, через четверть минуты её заносит
	if kind == "ground" and C.scar > 0 and near > 0 then
		local q = scar()
		local z = C.scar * (0.8 + math.random() * 0.5)
		q.k += 1 local my = q.k
		q.p.Size = V(z, z, 0.02) q.p.CFrame = CFrame.lookAt(pos + n * 0.05, pos + n * 2) * CFrame.Angles(0, 0, math.random() * 6.28)
		q.d.Color3 = tone(c, 0.95) q.d.Transparency = 0.05
		task.delay(15, function() if q.k == my then q.p.CFrame = FAR end end)
	end
end
function Hit.wood(mat): boolean return WOOD[mat] == true end
function Hit.init(folder: Instance) home = folder Run.Heartbeat:Connect(step) end
return Hit
