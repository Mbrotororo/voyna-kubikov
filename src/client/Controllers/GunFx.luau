-- Эффекты боя: вспышка, дым, гильзы, полёт пуль, искры, следы, кровь, взрывы. Всё считается у игрока, сервер шлёт только события.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Debris = game:GetService("Debris")
local Tween = game:GetService("TweenService")
local Guns = require(RS.Shared.Guns)
local Parts = require(RS.Shared.GunParts)
local Boom = require(script.Parent:WaitForChild("MapFx")) :: any
local Snd = require(script.Parent.GunSound)
local Ray = require(script.Parent.GunRay)
local Hit = require(script.Parent.GunHit)
local Fx = { order = 45, bullets = {}, onHit = nil, extra = nil } -- extra(b, путь, дальность): встреча с техникой, ставит MachineWorld
local V, C3 = Vector3.new, Color3.fromRGB
local cam = workspace.CurrentCamera
local U = "rbxassetid://"
local function img(n) return U .. string.format("%d", Parts.fx[n] or 0) end
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local home, rp
local FAR = CFrame.new(0, -5000, 0)
local NS, CS, NR = NumberSequence.new, ColorSequence.new, NumberRange.new
local function seq(...) local t, r = { ... }, {} for i = 1, #t, 2 do table.insert(r, NumberSequenceKeypoint.new(t[i], t[i + 1])) end return NS(r) end

local function part(size, color)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size p.CFrame = FAR
	if color then p.Color = color end
	return p
end
-- запас: берём по кругу, самый старый переиспользуется
local function ring(n, make)
	local t, i = {}, 0
	return function() i = i % n + 1 if not t[i] then t[i] = make() end return t[i] end, t
end
local function emitter(parent, d)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	for k, v in d do e[k] = v end
	e.Parent = parent
	return e
end

-- точка с готовыми частицами разных видов
local spot, hole, blot, casing, tracer
local idle = {} -- свободные следы пуль
local function makeSpot()
	local p = part(V(0.1, 0.1, 0.1)) p.Transparency = 1 p.Parent = home
	local a = Instance.new("Attachment") a.Parent = p
	local s = { p = p, a = a }
	s.drops = emitter(a, { Texture = img("drop"), Color = CS(C3(255, 255, 255)), Size = seq(0, 0.2, 1, 0.08), Lifetime = NR(0.35, 0.8), Speed = NR(5, 17), SpreadAngle = Vector2.new(38, 38), Acceleration = V(0, -42, 0), Drag = 1.2, Rotation = NR(0, 360), EmissionDirection = Enum.NormalId.Front, LightInfluence = 1, Orientation = Enum.ParticleOrientation.VelocityParallel })
	s.mist = emitter(a, { Texture = SMOKE, Color = CS(C3(120, 12, 10)), Size = seq(0, 0.3, 1, 1.5), Transparency = seq(0, 0.45, 1, 1), Lifetime = NR(0.2, 0.45), Speed = NR(2, 7), SpreadAngle = Vector2.new(30, 30), Drag = 4, Rotation = NR(0, 360), EmissionDirection = Enum.NormalId.Front, LightInfluence = 1 })
	s.dust = emitter(a, { Texture = SMOKE, Color = CS(C3(190, 180, 166)), Size = seq(0, 0.3, 1, 2.1), Transparency = seq(0, 0.35, 1, 1), Lifetime = NR(0.35, 0.9), Speed = NR(3, 9), SpreadAngle = Vector2.new(24, 24), Drag = 5, Rotation = NR(0, 360), RotSpeed = NR(-60, 60), EmissionDirection = Enum.NormalId.Front, LightInfluence = 1 })
	s.spark = emitter(a, { Texture = img("glow"), Color = CS(C3(255, 236, 180), C3(255, 120, 30)), Size = seq(0, 0.09, 1, 0.02), Lifetime = NR(0.12, 0.4), Speed = NR(14, 40), SpreadAngle = Vector2.new(50, 50), Acceleration = V(0, -50, 0), LightEmission = 1, LightInfluence = 0, Brightness = 6, EmissionDirection = Enum.NormalId.Front, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NS(1.6) })
	s.chip = emitter(a, { Texture = "", Color = CS(C3(150, 140, 126)), Size = seq(0, 0.12, 1, 0.09), Lifetime = NR(0.4, 0.9), Speed = NR(7, 17), SpreadAngle = Vector2.new(40, 40), Acceleration = V(0, -50, 0), Rotation = NR(0, 360), RotSpeed = NR(-400, 400), EmissionDirection = Enum.NormalId.Front, LightInfluence = 1 })
	return s
end
local function makeFace(name, size, z)
	local p = part(V(size, size, 0.02)) p.Transparency = 1 p.Parent = home
	local d = Instance.new("Decal") d.Face = Enum.NormalId.Front d.Texture = img(name) d.ZIndex = z or 1 d.Parent = p
	return p
end

local METAL = { [Enum.Material.Metal] = true, [Enum.Material.DiamondPlate] = true, [Enum.Material.CorrodedMetal] = true, [Enum.Material.SmoothPlastic] = true, [Enum.Material.Foil] = true }
local WOOD = { [Enum.Material.Wood] = true, [Enum.Material.WoodPlanks] = true }
-- inst: деталь или ответ GunRay (материал и цвет). cal: калибр из GunHit, fire: разрывной снаряд
function Fx.impact(inst, pos, n, dir, big, cal: number?, fire: boolean?)
	local data = type(inst) == "table"
	local far = (pos - cam.CFrame.Position).Magnitude
	local mat = inst.Material
	local metal = METAL[mat] or not data and inst.MaterialVariant ~= "" and METAL[inst.Material]
	local c = (data or inst:IsA("BasePart")) and inst.Color or C3(160, 150, 140)
	local earth = data and inst.id == 0 or not data and inst:IsA("Terrain")
	local kind = earth and "ground" or metal and "metal" or WOOD[mat] and "wood" or "stone"
	Snd.hit(pos, metal, big, earth)
	Hit.at(kind, pos, n, dir, c, cal or big and 2 or 1, fire, mat)
	if far > 900 or earth or data and inst.id < 0 and kind == "wood" then return end -- на земле и стволах дырок не рисуем
	local h = hole()
	h.Size = V(1, 1, 0.02) * V(big and 0.8 or WOOD[mat] and 0.3 or 0.4, big and 0.8 or WOOD[mat] and 0.3 or 0.4, 1)
	h.CFrame = CFrame.lookAt(pos + n * 0.012, pos + n) * CFrame.Angles(0, 0, math.random(0, 3) * math.pi / 2)
	h.Decal.Color3 = metal and C3(120, 120, 126) or c:Lerp(C3(255, 255, 255), 0.35)
	h.Decal.Transparency = 0
end

-- искры, вспышка и дымок на броне
function Fx.armor(pos, n, dir, big, cal: number?, fire: boolean?)
	Snd.armor(pos, big)
	Hit.at("metal", pos, n, dir, C3(120, 118, 116), cal or big and 4 or 1, fire)
end
-- трассер отскакивает от земли, камня и брони и уходит вверх
local function skip(b, r, dir)
	if not b.tracer or b.id == "rico" or b.fat and b.fat > 0.2 then return end
	local n = r.Normal
	local k = -dir:Dot(n)
	if math.random() > (k < 0.35 and 0.6 or k < 0.7 and 0.3 or 0.12) then return end
	local out = (dir - 2 * dir:Dot(n) * n + V(math.random() - 0.5, math.random() * 0.5, math.random() - 0.5) * 0.7).Unit
	Fx.shot({ pos = r.Position + n * 0.4, from = r.Position, vel = out * b.vel.Magnitude * (0.16 + math.random() * 0.16), g = { id = "rico", kind = "shell" }, skip = b.skip, reach = 420, life = 0.5 + math.random() * 0.7, tracer = true, color = b.color, fat = b.fat and b.fat * 0.7, noMachine = true })
end

-- клякса крови на поверхности
local function stain(pos, dir, size)
	local r = workspace:Raycast(pos, dir, rp)
	if not r or r.Instance:FindFirstAncestorOfClass("Model") and r.Instance.Parent:FindFirstChildOfClass("Humanoid") then return end
	local b = blot()
	b.Decal.Texture = img("blood" .. math.random(1, 3)) b.Decal.Transparency = 0.06
	b.Size = V(size, size, 0.02)
	local up = math.abs(r.Normal.Y) > 0.9 and V(1, 0, 0) or V(0, 1, 0)
	b.CFrame = CFrame.lookAt(r.Position + r.Normal * (0.014 + math.random() * 0.01), r.Position + r.Normal, up) * CFrame.Angles(0, 0, math.random() * 6.28)
	b:SetAttribute("t", os.clock())
end
Fx.stain = stain
-- попадание в бойца
function Fx.blood(limb, pos, dir, dmg)
	local s = spot()
	s.p.CFrame = CFrame.lookAt(pos, pos + dir)
	s.drops:Emit(math.clamp(8 + dmg // 5, 8, 34)) s.mist:Emit(dmg > 60 and 5 or 2)
	task.delay(0.02, function() s.p.CFrame = CFrame.lookAt(pos, pos - dir) s.drops:Emit(math.clamp(dmg // 8, 3, 10)) end)
	for i = 1, math.clamp(2 + dmg // 22, 2, 6) do
		local d = (dir + V(math.random() - 0.5, math.random() * 0.5 - 0.55, math.random() - 0.5) * 0.9).Unit
		task.delay(0.06 + i * 0.03, stain, pos, d * 13, 0.8 + math.random() * (dmg > 60 and 2.4 or 1.3))
	end
	if limb and limb:IsA("BasePart") then
		-- пятно на одежде
		local b = makeFace("blood" .. math.random(1, 3), math.clamp(0.55 + dmg / 110, 0.55, 1.05))
		b.Name = "Пятно" b.Anchored = false b.Massless = true
		local l = limb.CFrame:PointToObjectSpace(pos)
		local h = limb.Size / 2
		local f = limb:FindFirstChild("Форма") -- поверх формы, а не под ней
		if f then h = limb.Name:find("Torso") and h + V(0.05, 0, 0.13) or V(math.clamp(f.Size.X / 2, h.X, h.X * 1.3), h.Y, math.clamp(f.Size.Z / 2, h.Z, h.Z * 1.3)) end
		local best, face = -9, V(0, 0, -1)
		for _, a in { V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1), V(0, 0, -1) } do local q = l:Dot(a) - h:Dot(V(math.abs(a.X), 0, math.abs(a.Z))) if q > best then best = q face = a end end
		local k = h - V(0.15, 0.15, 0.15)
		local at = V(math.clamp(l.X, -k.X, k.X), math.clamp(l.Y, -k.Y, k.Y), math.clamp(l.Z, -k.Z, k.Z))
		at = face.X ~= 0 and V(face.X * (h.X + 0.012), at.Y, at.Z) or V(at.X, at.Y, face.Z * (h.Z + 0.012))
		b.CFrame = limb.CFrame * CFrame.lookAt(at, at + face)
		b.Size = V(math.min(b.Size.X, limb.Size.X), math.min(b.Size.Y, limb.Size.Y), 0.02)
		local w = Instance.new("WeldConstraint") w.Part0 = limb w.Part1 = b w.Parent = b
		b.Parent = limb
		-- кровь стекает вниз из раны
		local len = math.max(at.Y + h.Y - 0.05, 0.1)
		if #limb:GetChildren() < 26 then for i = 1, dmg > 40 and 3 or 2 do
			local w0 = 0.045 + math.random() * 0.05
			local q = part(V(w0, 0.05, 0.02), C3(118 + math.random(-14, 14), 8, 8)) q.Name = "Пятно" q.Material = Enum.Material.SmoothPlastic q.Reflectance = 0.06 q.Anchored = false q.Massless = true
			local off = (i - 2) * 0.12 + (math.random() - 0.5) * 0.08
			local top = CFrame.lookAt(at, at + face) * CFrame.new(off, -0.06, -0.002 * i)
			local j = Instance.new("Weld") j.Part0 = limb j.Part1 = q j.C0 = top j.Parent = q
			q.CFrame = limb.CFrame * top q.Parent = limb
			local L = math.min(len * (0.55 + math.random() * 0.45), 0.4 + dmg / 45)
			local ti = TweenInfo.new(1.6 + math.random() * 1.8, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			Tween:Create(q, ti, { Size = V(w0, L, 0.02) }):Play() Tween:Create(j, ti, { C0 = top * CFrame.new(0, -L / 2, 0) }):Play()
		end end
	end
end
-- капля из раны
function Fx.drip(limb)
	local p = limb.CFrame * V((math.random() - 0.5) * limb.Size.X, -limb.Size.Y * 0.3, (math.random() - 0.5) * limb.Size.Z)
	if (p - cam.CFrame.Position).Magnitude > 220 then return end
	local s = spot()
	s.p.CFrame = CFrame.lookAt(p, p + V(0, -1, 0.01))
	s.drops:Emit(2)
	task.delay(0.22, stain, p, V(0, -9, 0), 0.22 + math.random() * 0.4)
end

-- вспышка и дым у дула
local flashes = {}
-- струя огнемёта: у каждого дула своя, пока жмут на спуск
local jets = {}
local function jet(cf, g)
	local q, old = nil, nil
	for _, j in jets do if (j.p.Position - cf.Position).Magnitude < 8 and os.clock() - j.t < 0.6 then q = j end if not old or j.t < old.t then old = j end end
	if not q then
		if #jets < 5 then
			local p = part(V(0.2, 0.2, 0.2)) p.Transparency = 1 p.Parent = home
			local front = Enum.NormalId.Front
			local a = emitter(p, { Texture = "rbxasset://textures/particles/fire_main.dds", Color = CS(C3(255, 214, 130), C3(214, 62, 12)), Size = seq(0, 0.35, 0.25, 2.2, 0.8, 6.5, 1, 5), Transparency = seq(0, 0.25, 0.7, 0.35, 1, 1), Lifetime = NR(0.7, 1), Speed = NR(142, 158), SpreadAngle = Vector2.new(1.6, 1.6), Acceleration = V(0, -26, 0), Rotation = NR(0, 360), RotSpeed = NR(-120, 120), EmissionDirection = front, LightEmission = 0.85, LightInfluence = 0, Brightness = 3 })
			local b = emitter(p, { Texture = img("glow"), Color = CS(C3(255, 236, 180), C3(255, 130, 30)), Size = seq(0, 0.3, 0.3, 1.3, 1, 3), Transparency = seq(0, 0.2, 1, 1), Lifetime = NR(0.35, 0.6), Speed = NR(146, 156), SpreadAngle = Vector2.new(0.8, 0.8), Acceleration = V(0, -20, 0), EmissionDirection = front, LightEmission = 1, LightInfluence = 0, Brightness = 3 })
			local s = emitter(p, { Texture = SMOKE, Color = CS(C3(44, 40, 36)), Size = seq(0, 0.6, 0.5, 5, 1, 12), Transparency = seq(0, 1, 0.35, 0.72, 1, 1), Lifetime = NR(1.2, 2), Speed = NR(90, 130), SpreadAngle = Vector2.new(3, 3), Drag = 1.2, Acceleration = V(0, 5, 0), Rotation = NR(0, 360), EmissionDirection = front, LightInfluence = 1 })
			local l = Instance.new("PointLight") l.Color = C3(255, 150, 60) l.Range = 30 l.Parent = p
			q = { p = p, a = a, b = b, s = s, l = l, t = 0 }
			table.insert(jets, q)
		else q = old end
	end
	if os.clock() - q.t > 0.6 then Snd.at(cf.Position, "burst", 170, 1.3, 40) if q.snd then q.snd:Destroy() end q.snd = Snd.loop(q.p, "fire", 260, 1.25, 40) end
	q.t = os.clock()
	q.p.CFrame = cf
	q.a:Emit(5) q.b:Emit(2) q.s:Emit(1)
	q.l.Enabled = true q.l.Brightness = 2 + math.random()
	task.delay(0.22, function() if os.clock() - q.t > 0.2 then q.l.Enabled = false if q.snd then q.snd:Destroy() q.snd = nil end end end)
end
function Fx.muzzle(cf, g, near)
	if g.style == "flame" then jet(cf, g) return end
	local f = flashes[1]
	for _, q in flashes do if q.t < f.t then f = q end end
	f.t = os.clock()
	f.p.CFrame = cf
	local big = g.kind == "launch" and 3 or g.id == "m82" and 2.1 or (g.id == "awm" or g.id == "obrez") and 1.6 or g.slot == 2 and 0.65 or g.style == "pump" and 1.3 or 1
	local k = big * (near and 0.8 or 1.35)
	f.f1.Size = NS(0.75 * k) f.f2.Size = NS(0.42 * k)
	f.f1:Emit(1) f.f2:Emit(1)
	f.smoke:Emit(g.kind == "launch" and 14 or g.id == "m82" and 7 or (g.id == "obrez" or g.id == "awm" or g.id == "mosin") and 4 or 2)
	f.l.Enabled = true f.l.Brightness = (near and 1.6 or 0.9) * big f.l.Range = near and 9 + 7 * big or 8 + 4 * big
	task.delay(0.045, function() if os.clock() - f.t > 0.04 then f.l.Enabled = false end end)
end
-- пуск ракеты: облако позади трубы
function Fx.backblast(cf, long)
	local p = part(V(0.2, 0.2, 0.2)) p.Transparency = 1 p.CFrame = cf * CFrame.new(0, 0, long) * CFrame.Angles(0, math.pi, 0) p.Parent = home
	local e = emitter(p, { Texture = SMOKE, Color = CS(C3(176, 170, 158), C3(158, 153, 144)), Size = seq(0, 0.8, 0.3, 3.6, 1, 7), Transparency = seq(0, 0.45, 0.4, 0.7, 1, 1), Lifetime = NR(1, 2.6), Speed = NR(14, 46), SpreadAngle = Vector2.new(17, 17), Drag = 3.4, Rotation = NR(0, 360), RotSpeed = NR(-30, 30), EmissionDirection = Enum.NormalId.Front, LightInfluence = 1, Acceleration = V(0, 1.4, 0) })
	local fl = emitter(p, { Texture = img("flash1"), Size = seq(0, 3, 1, 0.5), Lifetime = NR(0.06, 0.12), Speed = NR(10, 20), LightEmission = 1, LightInfluence = 0, Brightness = 4, EmissionDirection = Enum.NormalId.Front, Rotation = NR(0, 360) })
	e:Emit(46) fl:Emit(4)
	Debris:AddItem(p, 5)
end

-- гильзы: своя простая физика, один-два отскока
local shells = {}
function Fx.shell(kind, size, cf, vel)
	local art = RS:FindFirstChild("GunArt")
	if not art or (cf.Position - cam.CFrame.Position).Magnitude > 90 then return end
	local q = casing()
	if q.kind ~= kind then if q.p then q.p:Destroy() end q.p = art.casing[kind]:Clone() q.base = art.casing[kind].Size q.p.CastShadow = false q.p.Parent = home q.kind = kind end
	q.p.Size = q.base * (kind == "rifle" and 0.42 * (size or 1) or kind == "pistol" and 0.2 * (size or 1) or 0.7)
	q.cf = cf q.v = vel q.w = V(math.random(-22, 22), math.random(-22, 22), math.random(-14, 14)) q.t = 0 q.n = 0
	shells[q] = true
end

-- белый след ракеты: лента дыма висит несколько секунд и расплывается. Клубы, свет и звук только у ближних: в залпе их 40 штук
local singing = 0 -- сколько ракет сейчас слышно
-- пуск из направляющих: назад бьёт огонь и бурый дым. Один источник на установку, пока идёт залп
local vents = {}
local function vent(pos, dir)
	if (pos - cam.CFrame.Position).Magnitude > 900 then return end
	local q, old = nil, nil
	for _, j in vents do if (j.p.Position - pos).Magnitude < 14 then q = j end if not old or j.t < old.t then old = j end end
	if not q and #vents < 4 then
		local p = part(V(0.2, 0.2, 0.2)) p.Transparency = 1 p.Parent = home
		local front = Enum.NormalId.Front
		q = { p = p, t = 0,
			fire = emitter(p, { Texture = "rbxasset://textures/particles/fire_main.dds", Color = CS(C3(255, 226, 150), C3(226, 84, 18)), Size = seq(0, 1.2, 0.4, 4.2, 1, 1.6), Transparency = seq(0, 0.1, 0.6, 0.35, 1, 1), Lifetime = NR(0.14, 0.3), Speed = NR(50, 90), SpreadAngle = Vector2.new(9, 9), Drag = 3, Rotation = NR(0, 360), EmissionDirection = front, LightEmission = 0.85, LightInfluence = 0, Brightness = 3 }),
			dust = emitter(p, { Texture = SMOKE, Color = CS(C3(150, 138, 120), C3(176, 168, 156)), Size = seq(0, 2, 0.25, 8, 1, 19), Transparency = seq(0, 0.35, 0.12, 0.12, 0.5, 0.45, 1, 1), Lifetime = NR(2.6, 4.6), Speed = NR(12, 46), SpreadAngle = Vector2.new(58, 58), Drag = 2.2, Acceleration = V(1.5, 4, 0), Rotation = NR(0, 360), RotSpeed = NR(-24, 24), EmissionDirection = front, LightInfluence = 1 }) }
		local l = Instance.new("PointLight") l.Color = C3(255, 176, 90) l.Range = 26 l.Enabled = false l.Parent = p q.l = l
		local a = Instance.new("Attachment") a.Position = V(0, 0, 27) a.Parent = p -- клубы у конца направляющих прячут обрез ленты дыма
		q.mist = emitter(a, { Texture = SMOKE, Color = CS(C3(172, 172, 172), C3(184, 184, 186)), Size = seq(0, 2, 0.3, 4.6, 1, 10), Transparency = seq(0, 0.5, 0.15, 0.45, 0.5, 0.68, 1, 1), Lifetime = NR(1.4, 2.6), Speed = NR(2, 16), SpreadAngle = Vector2.new(180, 180), Drag = 2, Acceleration = V(1.5, 3, 0), Rotation = NR(0, 360), RotSpeed = NR(-24, 24), LightInfluence = 1 })
		table.insert(vents, q)
	end
	q = q or old
	q.t = os.clock()
	q.p.CFrame = CFrame.lookAt(pos, pos - dir)
	q.fire:Emit(12) q.dust:Emit(9) q.mist:Emit(4)
	q.l.Enabled = true q.l.Brightness = 0.7
	task.delay(0.09, function() if os.clock() - q.t > 0.08 then q.l.Enabled = false end end)
end
local function smoke(b, m)
	local k = math.clamp(math.max(m.Size.X, m.Size.Y) * 4.5, 1.3, 6) * (b.chase and 0.6 or 1) -- толщина струи у сопла; chase: пустил свой самолёт, он летит следом сквозь дым
	local z = m.Size.Z / 2
	local a, c = Instance.new("Attachment"), Instance.new("Attachment")
	a.Position, c.Position = V(0, k / 2, z), V(0, -k / 2, z)
	if b.g.id == "mlrs" then vent(b.pos - b.vel.Unit * (z + 1), b.vel.Unit) b.pos += b.vel.Unit * 24 m.CFrame += b.vel.Unit * 24 end -- след начинается сразу за концом направляющих
	a.Parent, c.Parent = m, m
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1, t.FaceCamera = a, c, true
	t.Texture, t.TextureMode, t.TextureLength = img("trail"), Enum.TextureMode.Static, 20 * k
	t.Lifetime = b.chase and 2.4 or b.g.id == "mlrs" and 2.6 or math.clamp(k * 2.4, 2.5, 5.5)
	t.MinLength = 2
	local many = b.g.id == "mlrs" -- залп: десяток струй рядом, поэтому каждая прозрачнее, иначе сливаются в белую ленту
	t.Transparency = b.chase and seq(0, 0.45, 0.05, 0.22, 0.4, 0.5, 1, 1) or many and seq(0, 0.8, 0.05, 0.55, 0.3, 0.72, 0.7, 0.88, 1, 1) or seq(0, 0.45, 0.04, 0.16, 0.5, 0.32, 0.8, 0.68, 1, 1)
	t.WidthScale = many and seq(0, 0.12, 0.06, 0.5, 0.35, 1.3, 1, 3) or seq(0, 0.4, 0.05, 1, 0.35, 2.4, 1, 4.2)
	t.Color = many and CS(C3(160, 160, 160), C3(172, 174, 178)) or CS(C3(182, 185, 190)) t.LightInfluence = 1
	t.Parent = m
	b.ribbon, b.k = t, k
	b.trail = emitter(m, { Texture = SMOKE, Color = many and CS(C3(150, 148, 144), C3(166, 166, 168)) or CS(C3(186, 188, 192), C3(176, 180, 186)), Size = seq(0, 0.4 * k, 0.4, 1.3 * k, 1, 2.2 * k), Transparency = b.chase and seq(0, 0.75, 0.4, 0.85, 1, 1) or seq(0, 0.35, 0.5, 0.65, 1, 1), Lifetime = b.chase and NR(0.5, 1) or NR(1.4, 2.6), Rate = b.chase and 40 or 110, Speed = NR(0, 2), SpreadAngle = Vector2.new(180, 180), Rotation = NR(0, 360), LightInfluence = 0.9, Enabled = false })
	b.flame = emitter(m, { Texture = img("glow"), Color = CS(C3(255, 224, 150), C3(255, 96, 24)), Size = seq(0, 0.95 * k, 1, 0.25 * k), Lifetime = NR(0.05, 0.1), Rate = 70, LockedToPart = true, Speed = NR(6 * k, 14 * k), LightEmission = 1, LightInfluence = 0, Brightness = 2.2, EmissionDirection = Enum.NormalId.Back, Enabled = true })
	b.look = 0
end
-- что из этого видно и слышно с такого расстояния. Свист и рёв меняют тон: ракета летит на тебя, тон выше, улетает, ниже
local function near(b, dt)
	local to = b.pos - cam.CFrame.Position
	local far = to.Magnitude
	b.look -= dt
	if b.look <= 0 then
		b.look = 0.2
		b.trail.Enabled = far < 700
		if far < 500 and not b.lamp then
			local l = Instance.new("PointLight") l.Color = C3(255, 170, 80) l.Range = 26 l.Brightness = 3 l.Parent = b.model b.lamp = l
		elseif far > 600 and b.lamp then b.lamp:Destroy() b.lamp = nil end
		if not b.snd and far < 2600 and singing < 10 and b.model then
			singing += 1
			b.snd = Snd.loop(b.model, "thrust", b.id == "rpg7" and 230 or 270, 1, 60)
			b.song = Snd.scream(b.model, math.max((b.T or b.life or 6) - b.t, 2))
			b.tone = b.id == "rpg7" and 1.1 or 0.85
			if not b.snd then singing -= 1 end
		end
	end
	if not b.snd then return end
	local s = math.clamp(b.vel:Dot(to) / math.max(far, 1) / 1225, -1, 1)
	local want = s < 0 and 1 - s * 0.45 or 1 - s * 0.36
	b.dop = b.dop and b.dop + (want - b.dop) * math.min(dt * 9, 1) or want
	b.snd.PlaybackSpeed = b.tone * b.dop
	if b.song then b.song.PlaybackSpeed = b.song:GetAttribute("v") * b.dop end
end

-- полёт: пули, ракеты, гранаты. b = { pos, vel, g, mine, i, seq, from }
function Fx.shot(b)
	b.t = 0
	b.id = b.g.id
	b.reach = b.reach or b.g.reach and b.g.reach * Guns.M -- дальше не летит
	if b.g.kind == "launch" then
		local art = RS:FindFirstChild("GunArt")
		local m = b.body or art and art.rpg7.rocket:Clone() or part(V(0.3, 0.3, 1.4)) -- body: своя модель ракеты или бомбы
		m.Anchored = true m.CFrame = CFrame.lookAt(b.pos, b.pos + b.vel) m.Parent = home
		if b.id ~= "rpg7" and not b.body then m.Size = V(0.34, 0.34, 3.2) end
		b.model = m
		if b.drop then -- бомба падает без огня, со свистом
			b.snd = Snd.whistle(m, b.fallT or 6)
			Fx.bullets[b] = true return
		end
		smoke(b, m)
	elseif b.g.kind == "throw" then
		local art = RS:FindFirstChild("GunArt")
		local m = Instance.new("Model")
		if art then for _, p in art[b.id]:GetChildren() do if p.Name ~= "ring" and p.Name ~= "lever" then local c = p:Clone() c.Parent = m end end end
		m.Parent = home m.WorldPivot = CFrame.new() b.model = m b.spin = CFrame.identity b.w = V(math.random(-9, -5), math.random(-4, 4), 0) b.life = b.g.id == "rgd5" and 3.4 or b.g.id == "m18" and 2.2 or 9
	elseif b.tracer then
		local p = tracer()
		if p then p.Transparency = b.fat and 0 or 0.25 p.Color = b.color or C3(255, 206, 120) b.tr = p end
	end
	Fx.bullets[b] = true
end
local function stop(b)
	Fx.bullets[b] = nil
	if b.snd then b.snd:Destroy() b.snd = nil if b.ribbon then singing -= 1 end end
	if b.song then b.song:Destroy() b.song = nil end
	if b.tr then b.tr.CFrame = FAR table.insert(idle, b.tr) b.tr = nil end
	if b.trail then b.trail.Enabled = false b.flame.Enabled = false b.model.Transparency = 1 if b.lamp then b.lamp:Destroy() end Debris:AddItem(b.model, b.ribbon.Lifetime + 0.3)
	elseif b.model then b.model:Destroy() end
end
Fx.cut = stop -- убрать снаряд без попадания: его сбили в воздухе
local function human(inst)
	if not inst then return nil end -- ответ GunRay: дом, дерево или земля
	local m = inst:FindFirstAncestorOfClass("Model")
	while m and not m:FindFirstChildOfClass("Humanoid") do m = m:FindFirstAncestorOfClass("Model") end
	return m
end
Fx.human = human
local function fly(b, dt)
	b.t += dt
	local slow = b.g.kind == "launch"
	local g = b.grav and V(0, -b.grav, 0) or b.drop and V(0, -b.drop, 0) or slow and V(0, (b.id == "rpg7" or b.id == "rpg26" or b.id == "gustaf") and -9 or 0, 0) or V(0, b.g.kind == "throw" and -Guns.G * 1.7 or -Guns.G, 0)
	local v1 = b.vel + g * dt
	local d = (b.vel + v1) / 2 * dt
	local r: any = Ray.any(b.pos, d, b.skip)
	if Fx.extra then r = Fx.extra(b, d, r and r.Distance or d.Magnitude) or r end
	if b.guide then v1 = b.guide(b, dt) or v1 end
	b.vel = v1
	if b.g.kind == "throw" then
		if r then
			if b.id == "molotov" then Snd.at(r.Position, "glass", 260, 1, 40) Snd.at(r.Position, "burst", 240, 1, 40) stop(b) if b.mine then (b.onHit or Fx.onHit)(b, r) end return end
			b.pos = r.Position + r.Normal * 0.12
			local vn = r.Normal * b.vel:Dot(r.Normal)
			b.vel = (b.vel - vn) * 0.72 - vn * 0.34
			b.w = b.w * 0.6 + V(-b.vel.Z, 0, b.vel.X) * 0.8
			if b.vel.Magnitude > 5 then Snd.at(b.pos, "case", 130, 0.7, 14) end
			if b.vel.Magnitude < 1.5 then b.vel = Vector3.zero b.w = Vector3.zero end
		else b.pos += d end
		b.spin = CFrame.fromEulerAnglesXYZ(b.w.X * dt, b.w.Y * dt, b.w.Z * dt) * b.spin
		b.model:PivotTo(CFrame.new(b.pos) * b.spin)
		if b.t > b.life then stop(b) if b.mine then Fx.onHit(b, nil) end end
		return
	end
	if r then
		b.pos = r.Position
		stop(b)
		if type(r) == "table" and not r.world then
			Fx.armor(r.Position, r.Normal, d.Unit, b.fat ~= nil, b.cal, b.fire)
			skip(b, r, d.Unit)
			if b.mine then (b.onHit or Fx.onHit)(b, r) end
			return
		end
		local m = type(r) ~= "table" and human(r.Instance) or nil
		if b.g.style == "flame" then -- смесь догорает там, куда долетела
			if os.clock() - (Fx.lick or 0) > 0.12 then Fx.lick = os.clock() Fx.ember(r.Position) end
		elseif not m and not slow then Fx.impact(type(r) == "table" and r or r.Instance, r.Position, r.Normal, d.Unit, b.id == "m82" or b.fat ~= nil, b.cal, b.fire) skip(b, r, d.Unit) end
		if b.mine then (b.onHit or Fx.onHit)(b, r, m) end
		return
	end
	if b.fuse and b.fuse(b, d) then stop(b) if b.mine then (b.onHit or Fx.onHit)(b, nil) end return end -- взрыватель рядом с целью
	-- чужая ракета пронеслась рядом: вой и хлопок воздуха
	if b.ribbon and not b.mine and not b.wz then
		local to = cam.CFrame.Position - b.pos
		local k = to:Dot(d) / math.max(d:Dot(d), 1e-6)
		if k > 0 and k < 1 then local p = b.pos + d * k if (p - cam.CFrame.Position).Magnitude < 110 then b.wz = true Snd.at(p, "whiz", 520, 0.42, 60) Snd.at(p, "jetby", 330, 1.35, 70) end end
	end
	-- чужая пуля прошла рядом с головой
	if not b.mine and not slow and not b.wz and b.id ~= "rico" and b.id ~= "flame" then
		local to = cam.CFrame.Position - b.pos
		local k = to:Dot(d) / math.max(d:Dot(d), 1e-6)
		if k > 0 and k < 1 then local p = b.pos + d * k if (p - cam.CFrame.Position).Magnitude < 16 then b.wz = true Snd.at(p, "whiz", b.fat and 260 or 150, b.fat and 0.7 or 1, 14) end end
	end
	b.pos += d
	if b.model then b.model.CFrame = CFrame.lookAt(b.pos, b.pos + b.vel) end
	if b.ribbon then near(b, dt) end
	if b.tr then
		local L = math.min(b.vel.Magnitude * 0.011, (b.pos - b.from).Magnitude, 34)
		local w = b.fat or 0.05
		b.tr.Size = V(w, w, math.max(L, 0.1)) b.tr.CFrame = CFrame.lookAt(b.pos - b.vel.Unit * L / 2, b.pos)
	end
	if b.t > (b.life or slow and 8 or 3) or b.pos.Y < -200 or b.reach and (b.pos - b.from).Magnitude > b.reach then stop(b) if slow and b.mine then (b.onHit or Fx.onHit)(b, nil) end end
end

-- взрыв, дым, огонь
function Fx.boom(pos, r)
	Snd.boom(pos, r)
	local p = part(V(0.2, 0.2, 0.2)) p.Transparency = 1 p.Position = pos p.Parent = home
	local k = r / 6
	Boom.fireball(pos, r)
	local smoke = emitter(p, { Texture = SMOKE, Color = CS(C3(66, 60, 54), C3(120, 114, 106)), Size = seq(0, 3 * k, 0.3, 9 * k, 1, 15 * k), Transparency = seq(0, 0.15, 0.5, 0.5, 1, 1), Lifetime = NR(1.6, 4), Speed = NR(4 * k, 18 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = V(0, 5, 0), Rotation = NR(0, 360), RotSpeed = NR(-20, 20), LightInfluence = 1 })
	local spark = emitter(p, { Texture = img("glow"), Color = CS(C3(255, 230, 160), C3(255, 110, 30)), Size = seq(0, 0.35, 1, 0.05), Lifetime = NR(0.4, 1.1), Speed = NR(30 * k, 80 * k), SpreadAngle = Vector2.new(180, 180), Acceleration = V(0, -50, 0), LightEmission = 1, LightInfluence = 0, Brightness = 5, Orientation = Enum.ParticleOrientation.VelocityParallel })
	spark:Emit(34) task.delay(0.3, function() smoke:Emit(14) end)
	local l = Instance.new("PointLight") l.Color = C3(255, 180, 90) l.Range = 60 l.Brightness = Boom.lamp(7) l.Parent = p
	game:GetService("TweenService"):Create(l, TweenInfo.new(0.4), { Brightness = 0 }):Play()
	Debris:AddItem(p, 5)
	local d = (pos - cam.CFrame.Position).Magnitude
	Fx.shake = math.max(Fx.shake or 0, math.clamp(1.6 * k * (1 - d / (110 * k)), 0, 2))
end
function Fx.smoke(pos, long)
	Snd.at(pos, "pop", 120, 1.4, 30) Snd.at(pos, "hiss", 130, 1, 26, 0.1)
	local p = part(V(5, 1, 5)) p.Transparency = 1 p.Position = pos + V(0, 0.6, 0) p.Parent = home
	local e = emitter(p, { Texture = SMOKE, Color = CS(C3(216, 218, 216)), Size = seq(0, 2, 0.12, 9, 1, 17), Transparency = seq(0, 0.6, 0.08, 0.05, 0.75, 0.25, 1, 1), Lifetime = NR(7, 10), Rate = 16, Speed = NR(2, 7), SpreadAngle = Vector2.new(80, 80), Drag = 0.7, Acceleration = V(0.5, 0.35, 0), Rotation = NR(0, 360), RotSpeed = NR(-9, 9), LightInfluence = 1, Enabled = true })
	task.delay(long, function() e.Enabled = false end)
	Debris:AddItem(p, long + 11)
end
-- короткий язык пламени на месте попадания
local embers = {}
function Fx.ember(pos)
	local q = nil
	for _, e in embers do if os.clock() - e.t > 2.4 or (e.p.Position - pos).Magnitude < 1.4 then q = e break end end
	if not q then
		if #embers >= 26 then return end
		local p = part(V(1.6, 0.2, 1.6)) p.Transparency = 1 p.Parent = home
		q = { p = p, t = 0, f = emitter(p, { Texture = "rbxasset://textures/particles/fire_main.dds", Color = CS(C3(255, 220, 140), C3(220, 70, 14)), Size = seq(0, 1.4, 0.4, 2.8, 1, 0.4), Transparency = seq(0, 0.3, 1, 1), Lifetime = NR(0.4, 0.8), Rate = 22, Speed = NR(3, 7), LightEmission = 0.8, LightInfluence = 0, Brightness = 2.4, Rotation = NR(0, 360) }) }
		table.insert(embers, q)
	end
	q.t = os.clock() q.p.Position = pos q.f.Enabled = true
	task.delay(2, function() if os.clock() - q.t > 1.9 then q.f.Enabled = false end end)
end
function Fx.fire(pos, long)
	for i = 0, 6 do
		local a = i * 1.05
		local at = i == 0 and pos or pos + V(math.cos(a) * 2.6, 0.5, math.sin(a) * 2.6)
		rp.FilterDescendantsInstances = { home }
		local r = workspace:Raycast(at + V(0, 1, 0), V(0, -7, 0), rp)
		local p = part(V(2, 0.2, 2)) p.Transparency = 1 p.Position = r and r.Position or at p.Parent = home
		local f = emitter(p, { Texture = "rbxasset://textures/particles/fire_main.dds", Color = CS(C3(255, 220, 140), C3(220, 70, 14)), Size = seq(0, 1.6, 0.5, 2.6, 1, 0.4), Transparency = seq(0, 0.3, 1, 1), Lifetime = NR(0.4, 0.9), Rate = 26, Speed = NR(3, 7), LightEmission = 0.8, LightInfluence = 0, Brightness = 2.4, Rotation = NR(0, 360), Enabled = true })
		local s = emitter(p, { Texture = SMOKE, Color = CS(C3(40, 38, 36)), Size = seq(0, 1.2, 1, 5), Transparency = seq(0, 0.6, 1, 1), Lifetime = NR(1.4, 2.6), Rate = 4, Speed = NR(5, 9), LightInfluence = 1, Enabled = true })
		if i == 0 then local s1 = Snd.loop(p, "fire", 90, 1, 22) if s1 then Debris:AddItem(s1, long) end end
		if i == 0 then local l = Instance.new("PointLight") l.Color = C3(255, 150, 60) l.Range = 26 l.Brightness = 3 l.Parent = p Debris:AddItem(l, long) end
		task.delay(long, function() f.Enabled = false s.Enabled = false end)
		Debris:AddItem(p, long + 3)
	end
end

function Fx.start()
	home = Instance.new("Folder") home.Name = "Эффекты" home.Parent = workspace
	Fx.home = home
	Hit.init(home)
	do -- картинка дыма всегда в работе: невидимая лента перед камерой. Иначе Roblox выгружает её, и первая ракета летит с голой белой полосой
		local p = part(V(0.1, 0.1, 0.1)) p.Transparency = 1 p.Parent = home
		local a, c = Instance.new("Attachment"), Instance.new("Attachment") a.Position, c.Position = V(-14, 0, 0), V(14, 0, 0) a.Parent, c.Parent = p, p
		local t = Instance.new("Beam") t.Attachment0, t.Attachment1, t.Texture, t.Width0, t.Width1, t.FaceCamera, t.Transparency = a, c, img("trail"), 7, 7, true, NumberSequence.new(0.997) t.Parent = p
		Run.RenderStepped:Connect(function() p.CFrame = cam.CFrame * CFrame.new(0, 0, -40) end)
		task.spawn(function() local l = { t } for n in Parts.fx do table.insert(l, emitter(p, { Texture = img(n), Enabled = false })) end pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end) end)
	end
	rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances = { home, cam }
	spot = ring(40, makeSpot)
	local holes
	hole, holes = ring(160, function() return makeFace("hole", 0.4) end)
	local blots
	blot, blots = ring(140, function() return makeFace("blood1", 1, 2) end)
	casing = ring(50, function() return { kind = "" } end)
	local made = 0
	tracer = function() -- свободный след пули; все заняты: пуля летит без следа, чужой не отбираем
		local p = table.remove(idle)
		if p or made >= 240 then return p end
		made += 1
		p = part(V(0.05, 0.05, 4), C3(255, 206, 120)) p.Material = Enum.Material.Neon p.Parent = home
		return p
	end
	for i = 1, 10 do
		local p = part(V(0.05, 0.05, 0.05)) p.Transparency = 1 p.Parent = home
		local d = { Lifetime = NR(0.045), Speed = NR(0), Rotation = NR(0, 360), LightEmission = 1, LightInfluence = 0, Brightness = 5, LockedToPart = true, ZOffset = 0.3 }
		d.Texture = img("flash1") local f1 = emitter(p, d) d.Texture = img("flash2") local f2 = emitter(p, d)
		local sm = emitter(p, { Texture = SMOKE, Color = CS(C3(190, 188, 184)), Size = seq(0, 0.15, 1, 1.1), Transparency = seq(0, 0.72, 1, 1), Lifetime = NR(0.4, 1), Speed = NR(2, 7), SpreadAngle = Vector2.new(16, 16), Drag = 4, Acceleration = V(0, 1.2, 0), Rotation = NR(0, 360), EmissionDirection = Enum.NormalId.Front, LightInfluence = 1 })
		local l = Instance.new("PointLight") l.Color = C3(255, 200, 120) l.Enabled = false l.Parent = p
		flashes[i] = { p = p, f1 = f1, f2 = f2, smoke = sm, l = l, t = 0 }
	end
	-- сломали кубики: убираем висящие следы рядом
	task.spawn(function()
		local op = RS:WaitForChild("Op", 20)
		if not op then return end
		local VV = require(script.Parent.VoxView)
		op.OnClientEvent:Connect(function(rec)
			local o = VV.Objs[rec[1]]
			if not o or type(rec[2]) ~= "number" or not rec[5] then return end
			local q, r = o.at + V(rec[2], rec[3], rec[4]), rec[5] + 1.4
			for _, l in { holes, blots } do for _, p in l do if (p.Position - q).Magnitude < r then p.CFrame = FAR end end end
		end)
	end)
	Run.Heartbeat:Connect(function(dt)
		dt = math.min(dt, 0.1)
		for b in Fx.bullets do fly(b, dt) end
		rp.FilterDescendantsInstances = { home, cam }
		for q in shells do
			q.t += dt
			q.v += V(0, -36, 0) * dt
			local d = q.v * dt
			local r = q.n < 3 and workspace:Raycast(q.cf.Position, d, rp)
			if r then
				q.n += 1
				local vn = r.Normal * q.v:Dot(r.Normal)
				q.v = (q.v - vn) * 0.5 - vn * 0.3 q.w *= 0.5
				if q.n >= 3 or q.v.Magnitude < 1.2 then q.v = Vector3.zero q.w = Vector3.zero q.n = 3 shells[q] = nil q.p.CFrame = CFrame.lookAt(r.Position + r.Normal * 0.03, r.Position + r.Normal * 0.03 + q.cf.LookVector * V(1, 0, 1)) task.delay(9, function() if not shells[q] then q.p.CFrame = FAR end end) continue end
				q.cf = q.cf.Rotation + r.Position + r.Normal * 0.04
			else q.cf = q.cf.Rotation + q.cf.Position + d end
			q.cf = CFrame.new(q.cf.Position) * CFrame.fromEulerAnglesXYZ(q.w.X * dt, q.w.Y * dt, q.w.Z * dt) * q.cf.Rotation
			q.p.CFrame = q.cf
			if q.t > 4 then shells[q] = nil q.p.CFrame = FAR end
		end
		local t = os.clock()
		for _, b in blots do
			local age = t - (b:GetAttribute("t") or t)
			if age > 34 then b.Decal.Transparency = math.min(1, 0.06 + (age - 34) / 8) end
		end
		Fx.shake = math.max((Fx.shake or 0) - dt * 2.6, 0)
	end)
end
return Fx
