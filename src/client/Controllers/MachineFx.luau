-- Эффекты техники: выстрел пушки, пыль, обломки брони, сбитая гусеница на земле, пожар, взрыв боеукладки и улетающая башня.
local RS = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")
local Mech = require(RS.Shared.Mech)
local Ground = require(RS.Shared.Ground)
local Parts = require(RS.Shared.GunParts)
local Fx = require(script.Parent.GunFx)
local Paint = require(script.Parent.MachinePaint)
local MFx = {}
local V, C3 = Vector3.new, Color3.fromRGB
local NS, CS, NR = NumberSequence.new, ColorSequence.new, NumberRange.new
local SMOKE, FIRE = "rbxasset://textures/particles/smoke_main.dds", "rbxasset://textures/particles/fire_main.dds"
local cam = workspace.CurrentCamera
local function img(n) return "rbxassetid://" .. string.format("%d", Parts.fx[n]) end
local function seq(...) local t, r = { ... }, {} for i = 1, #t, 2 do table.insert(r, NumberSequenceKeypoint.new(t[i], t[i + 1])) end return NS(r) end
local function emit(parent, d) local e = Instance.new("ParticleEmitter") e.Enabled = false e.LightInfluence = 1 e.Rotation = NR(0, 360) for k, v in d do e[k] = v end e.Parent = parent return e end
local function bit(size, color)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size p.Color = color
	return p
end

-- пушка: огонь вперёд, дым кольцом, пыль под дулом
function MFx.blast(mz, k, ground)
	if k < 0.5 then Fx.muzzle(mz, { kind = "gun", id = k > 0.2 and "m82" or "ak12", slot = 1 }, false) return end
	local d = (mz.Position - cam.CFrame.Position).Magnitude
	if d > 2600 then return end
	local p = bit(V(0.2, 0.2, 0.2), C3(0, 0, 0)) p.Transparency = 1 p.CFrame = mz p.Parent = Fx.home
	local F = Enum.NormalId.Front
	emit(p, { Texture = img("flash1"), Size = seq(0, 5, 1, 9), Lifetime = NR(0.05, 0.09), Speed = NR(12, 30), LightEmission = 1, LightInfluence = 0, Brightness = 5, EmissionDirection = F }):Emit(3)
	emit(p, { Texture = FIRE, Color = CS(C3(255, 230, 170), C3(220, 80, 20)), Size = seq(0, 1.6, 0.4, 4.6, 1, 1.5), Transparency = seq(0, 0, 1, 1), Lifetime = NR(0.08, 0.24), Speed = NR(30, 90), SpreadAngle = Vector2.new(9, 9), Drag = 6, LightEmission = 1, LightInfluence = 0, Brightness = 4, EmissionDirection = F }):Emit(16)
	emit(p, { Texture = SMOKE, Color = CS(C3(206, 200, 190)), Size = seq(0, 1.5, 0.3, 6, 1, 11), Transparency = seq(0, 0.25, 0.5, 0.6, 1, 1), Lifetime = NR(1, 2.8), Speed = NR(8, 46), SpreadAngle = Vector2.new(20, 20), Drag = 3.6, RotSpeed = NR(-30, 30), EmissionDirection = F, Acceleration = V(0, 1.5, 0) }):Emit(26)
	local l = Instance.new("PointLight") l.Color = C3(255, 196, 120) l.Range = 60 l.Brightness = Ground.kind == "winter" and 2 or 8 l.Parent = p
	game:GetService("TweenService"):Create(l, TweenInfo.new(0.16), { Brightness = 0 }):Play()
	if ground and mz.Y - ground < 14 then
		local g = bit(V(7, 0.2, 7), C3(0, 0, 0)) g.Transparency = 1 g.Position = V(mz.X, ground + 0.3, mz.Z) + mz.LookVector * V(1, 0, 1) * 3 g.Parent = Fx.home
		emit(g, { Texture = SMOKE, Color = CS(C3(176, 162, 138)), Size = seq(0, 2, 1, 10), Transparency = seq(0, 0.4, 0.5, 0.7, 1, 1), Lifetime = NR(0.8, 2.2), Speed = NR(6, 26), SpreadAngle = Vector2.new(84, 84), Drag = 3.4, RotSpeed = NR(-40, 40) }):Emit(24)
		Debris:AddItem(g, 3)
	end
	Debris:AddItem(p, 3.2)
	Fx.shake = math.max(Fx.shake or 0, math.clamp(1.5 * (1 - d / 160), 0, 1.5))
end

-- кубики брони разлетаются
local chips, pool = {}, {}
function MFx.chips(pos, out, n, c)
	if (pos - cam.CFrame.Position).Magnitude > 700 then return end
	local main = c and c.color or C3(92, 98, 70)
	for _ = 1, n do
		local q = table.remove(pool) or { p = bit(V(0.357, 0.357, 0.357), main) }
		q.p.Color = math.random() < (c and c.air and 0.3 or 0.55) and C3(38, 36, 34) or main
		local z = c and c.air and (c.big and 1.1 or 0.62) or 0.357
		q.p.Size = V(z, z, z)
		q.p.Material = math.random() < 0.3 and Enum.Material.Neon or Enum.Material.SmoothPlastic
		if q.p.Material == Enum.Material.Neon then q.p.Color = C3(255, 140, 50) end
		q.p.Parent = Fx.home
		q.cf = CFrame.new(pos + out * 0.4) q.v = (out + V(math.random() - 0.5, math.random() * 0.8 - 0.1, math.random() - 0.5) * 1.5).Unit * (9 + math.random() * 26) q.w = V(math.random(-12, 12), math.random(-12, 12), math.random(-12, 12)) q.t = 0
		chips[q] = true
	end
end
game:GetService("RunService").Heartbeat:Connect(function(dt)
	dt = math.min(dt, 0.1)
	for q in chips do
		q.t += dt
		q.v += V(0, -38, 0) * dt
		local p = q.cf.Position + q.v * dt
		local g = Ground.height(p.X, p.Z) + 0.18
		if p.Y < g then p = V(p.X, g, p.Z) q.v = q.v * V(0.5, -0.3, 0.5) q.w *= 0.4 end
		q.cf = CFrame.new(p) * CFrame.fromEulerAnglesXYZ(q.w.X * dt, q.w.Y * dt, q.w.Z * dt) * q.cf.Rotation
		q.p.CFrame = q.cf
		if q.t > 0.5 and q.p.Material == Enum.Material.Neon then q.p.Material = Enum.Material.SmoothPlastic q.p.Color = C3(44, 40, 36) end
		if q.t > 5 then chips[q] = nil q.p.Parent = nil if #pool < 160 then table.insert(pool, q) else q.p:Destroy() end end
	end
end)

local function boxOf(m, name) for _, q in m.box do if q.name == name then return q end end return m.box[1] end
local function spotAt(m, part, lp) local q = boxOf(m, part) local a = Instance.new("Attachment") a.CFrame = q.at:Inverse() * CFrame.new(lp) a.Parent = q.p return a end
-- дымок из пробоины
function MFx.smokeHole(m, part, lp)
	m.holes = (m.holes or 0) + 1
	if m.holes > 5 then return end
	local a = spotAt(m, part, lp)
	local e = emit(a, { Texture = SMOKE, Color = CS(C3(52, 48, 44), C3(120, 116, 110)), Size = seq(0, 0.4, 1, 3), Transparency = seq(0, 0.45, 1, 1), Lifetime = NR(1, 2.2), Rate = 9, Speed = NR(1, 3), Acceleration = V(0, 5, 0), Enabled = true })
	task.delay(14, function() e.Enabled = false m.holes -= 1 Debris:AddItem(a, 3) end)
end

-- лента лежит на земле за машиной; у колёсной отлетает колесо
function MFx.belt(m, left)
	MFx.beltOff(m, left)
	m.belts = m.belts or {}
	local f = Instance.new("Folder") f.Name = "Гусеница" f.Parent = Fx.home
	local hull = m.spec.parts[1].b
	local s = m.spec.cell
	local x = (left and -1 or 1) * (hull.nx / 2 - (m.c.kind == "tank" and 4.5 or 2)) * s
	if m.c.kind == "tank" then
		local w = 5.4 * s
		local z = -hull.nz * 0.3 * s
		for i = 0, 27 do
			local side = math.sin(i * 0.33) * math.max(0, i - 13) * 0.06 * (left and -1 or 1)
			local q = m.cf * V(x + side, 0, z + i * 0.86)
			local up = Ground.height(q.X, q.Z) + 0.12 + (i < 3 and (3 - i) * 0.5 or 0) + math.max(0, math.sin(i * 0.9)) * 0.1
			local p = bit(V(w, 0.2, 0.78), i % 2 == 0 and C3(52, 49, 46) or C3(70, 66, 60))
			p.CFrame = CFrame.new(q.X, up, q.Z) * m.cf.Rotation * CFrame.Angles(math.sin(i * 0.9) * 0.09 + (i < 3 and 0.5 or 0), side * 0.06, 0)
			p.Parent = f
			if i % 2 == 0 then local r = bit(V(w * 0.94, 0.1, 0.14), C3(36, 34, 32)) r.CFrame = p.CFrame * CFrame.new(0, 0.14, 0) r.Parent = f end
		end
	else
		local p = bit(V(1.3, 3.9, 3.9), C3(32, 32, 35)) p.Shape = Enum.PartType.Cylinder
		local h = bit(V(1.36, 2.1, 2.1), C3(84, 88, 62)) h.Shape = Enum.PartType.Cylinder
		local q = m.cf * V(x + (left and -4 or 4), 0, -hull.nz * 0.24 * s)
		local cf = CFrame.new(q.X, Ground.height(q.X, q.Z) + 0.66, q.Z) * CFrame.Angles(0, math.random() * 6, math.pi / 2)
		p.CFrame = cf h.CFrame = cf p.Parent = f h.Parent = f
	end
	m.belts[left and "L" or "R"] = f
end
function MFx.beltOff(m, left) local k = left and "L" or "R" if m.belts and m.belts[k] then m.belts[k]:Destroy() m.belts[k] = nil end end

-- тяжёлая машина грохнулась о землю: пыль в стороны
function MFx.thud(pos)
	local p = bit(V(6, 1, 12), C3(0, 0, 0)) p.Transparency = 1 p.Position = pos p.Parent = Fx.home
	emit(p, { Texture = SMOKE, Color = CS(C3(150, 134, 108)), Size = seq(0, 4, 1, 16), Transparency = seq(0, 0.45, 1, 1), Lifetime = NR(1.2, 2.6), Speed = NR(8, 26), SpreadAngle = Vector2.new(85, 85), Drag = 2 }):Emit(26)
	Debris:AddItem(p, 4)
end
-- ствол вырвало из башни: у машины его нет, рядом летит и падает его копия
function MFx.gunOff(m, gone, quiet)
	if not gone then for _, p in m.gunOff or {} do p.Transparency = 0 p.CastShadow = true end m.gunOff = nil return end
	if m.gunOff then return end
	m.gunOff = {}
	local list = {}
	for it, e in m.view.parts.gun or {} do if e.p.Transparency < 1 then table.insert(list, e.p) end end
	-- маска остаётся в башне, вылетает всё, что впереди неё
	table.sort(list, function(a, b) return (m.cf:PointToObjectSpace(a.Position)).Z > (m.cf:PointToObjectSpace(b.Position)).Z end)
	local model = Instance.new("Model") model.Name = "Ствол"
	for i, p in list do
		if i == 1 and #list > 1 then continue end
		table.insert(m.gunOff, p)
		if not quiet then local c = p:Clone() c.Anchored = false c.CanCollide = true c.CanQuery = false c.Massless = i > 2 c.Parent = model if model.PrimaryPart then local w = Instance.new("WeldConstraint") w.Part0, w.Part1 = model.PrimaryPart, c w.Parent = c else model.PrimaryPart = c end end
		p.Transparency = 1 p.CastShadow = false
	end
	local c = model.PrimaryPart
	if quiet or not c then return end
	model.Parent = Fx.home
	c.AssemblyLinearVelocity = V(math.random(-22, 22), 42 + math.random() * 22, math.random(-22, 22))
	c.AssemblyAngularVelocity = V(math.random(-5, 5), math.random(-4, 4), math.random(-5, 5))
	Debris:AddItem(model, 25)
	Fx.boom(c.Position, 2)
end
function MFx.fire(m, on)
	if m.flame then for _, e in m.flame do e.Enabled = false Debris:AddItem(e.Parent, 4) end m.flame = nil end
	if not on then return end
	local nz = m.spec.parts[1].b.nz
	local a = spotAt(m, "hull", m.c.air and V(0, m.c.mid + 1, m.c.len * 0.16) or V(0, 13, nz * 0.3) * m.spec.cell)
	m.flame = { emit(a, { Texture = FIRE, Color = CS(C3(255, 226, 150), C3(220, 70, 16)), Size = seq(0, 1.4, 0.5, 3.4, 1, 0.6), Transparency = seq(0, 0.2, 1, 1), Lifetime = NR(0.5, 1.1), Rate = 40, Speed = NR(4, 9), SpreadAngle = Vector2.new(26, 26), LightEmission = 0.9, LightInfluence = 0, Brightness = 3, Enabled = true }),
		emit(a, { Texture = SMOKE, Color = CS(C3(26, 24, 22), C3(70, 66, 62)), Size = seq(0, 2, 1, 11), Transparency = seq(0, 0.3, 0.7, 0.6, 1, 1), Lifetime = NR(2.5, 5), Rate = 14, Speed = NR(7, 13), Acceleration = V(1, 3, 0), RotSpeed = NR(-20, 20), Enabled = true }) }
	local l = Instance.new("PointLight") l.Color = C3(255, 150, 60) l.Range = 26 l.Brightness = 2.5 l.Parent = a
end

-- гибель: копоть, столб дыма; если рванула боеукладка, башня улетает
-- обгорел: обшивка и кубики под ней чернеют
function MFx.char(m)
	if m.black then return end
	m.black = true
	local pal = {} for i, k in m.spec.pal do local z = table.clone(k) z.c = k.c:Lerp(C3(22, 20, 19), 0.72) pal[i] = z end m.spec.pal = pal -- кубики, которые откроются потом, тоже горелые
	for _, list in m.view.parts do for _, e in list do if e.p:GetAttribute("Paint") then Paint.burn(e.p) elseif e.p.Transparency < 1 then e.p.Color = e.p.Color:Lerp(C3(22, 20, 19), 0.72) e.p.Reflectance = 0 if e.p.Material == Enum.Material.Neon or e.p.Material == Enum.Material.Glass then e.p.Material = Enum.Material.SmoothPlastic end end end end
end
-- fly: сбит в воздухе, краска ещё цела, почернеет после удара
function MFx.wreck(m, how, seed, quiet, fly)
	if not fly then MFx.char(m) end
	local a = spotAt(m, "hull", m.c.air and V(0, m.c.mid + 1, 2) or V(0, 14, 2) * m.spec.cell)
	emit(a, { Texture = SMOKE, Color = CS(C3(20, 18, 17), C3(64, 60, 56)), Size = seq(0, 3, 0.4, 11, 1, 22), Transparency = seq(0, 0.2, 0.6, 0.5, 1, 1), Lifetime = NR(5, 9), Rate = fly and 34 or 9, Speed = NR(9, 15), Acceleration = V(1.6, 1.5, 0), RotSpeed = NR(-14, 14), Enabled = true })
	emit(a, { Texture = FIRE, Color = CS(C3(255, 220, 140), C3(210, 64, 14)), Size = seq(0, 2, 0.5, 4.5, 1, 1), Transparency = seq(0, 0.2, 1, 1), Lifetime = NR(0.5, 1.2), Rate = 30, Speed = NR(4, 11), SpreadAngle = Vector2.new(30, 30), LightEmission = 0.9, LightInfluence = 0, Brightness = 3, Enabled = true })
	if fly then -- падает с высоты: сплошной чёрный шлейф, одни клубы на такой скорости рвутся на точки
		local c = a:Clone() c:ClearAllChildren() a.CFrame *= CFrame.new(0, 2.6, 0) c.CFrame *= CFrame.new(0, -2.6, 0) c.Parent = a.Parent
		local t = Instance.new("Trail") t.Attachment0, t.Attachment1, t.FaceCamera = a, c, true
		t.Texture, t.TextureMode, t.TextureLength = img("trail"), Enum.TextureMode.Static, 60
		t.Lifetime, t.MinLength, t.LightInfluence = 5, 2, 0.7
		t.Color = CS(C3(26, 23, 21), C3(74, 70, 66)) t.WidthScale = seq(0, 0.5, 0.1, 1.6, 1, 6) t.Transparency = seq(0, 0.1, 0.5, 0.35, 1, 1)
		t.Parent = a.Parent
	end
	if quiet then return end
	local top = (m.cf * CFrame.new(0, 5, 0)).Position
	Fx.boom(top, how == "ammo" and 9 or 4) MFx.chips(top, V(0, 1, 0), 40, m.c)
	if how == "ammo" and not m.c.air then
		local r = Random.new(seed)
		local b = Mech.bases(m.spec, { cf = m.cf, yaw = m.yaw, pitch = m.pitch })
		if not b.turret then return end -- без башни срывать нечего
		m.lost = { cf = b.turret, gun = b.turret:Inverse() * b.gun, mg = b.mg and b.turret:Inverse() * b.mg, v = V(r:NextNumber(-9, 9), r:NextNumber(34, 48), r:NextNumber(-9, 9)), w = V(r:NextNumber(-2.5, 2.5), r:NextNumber(-2, 2), r:NextNumber(-2.5, 2.5)), t = 0 }
		m.grids.turret = buffer.create(buffer.len(m.grids.turret)) m.grids.gun = buffer.create(buffer.len(m.grids.gun))
	end
end
function MFx.clear(m)
	MFx.beltOff(m, true) MFx.beltOff(m, false)
end

function MFx.step(m, dt)
	-- пыль из-под гусениц
	local v = math.abs(m.v or 0)
	if v > 5 and not m.dead and not m.dust and not m.c.air then
		m.dust = {}
		for _, sx in { -1, 1 } do
			local b = m.spec.parts[1].b
			local a = spotAt(m, "hull", V(sx * b.nx * 0.36, 1, b.nz * 0.42) * m.spec.cell)
			table.insert(m.dust, emit(a, { Texture = SMOKE, Color = CS(C3(168, 154, 130)), Size = seq(0, 1, 1, 6.5), Transparency = seq(0, 0.62, 1, 1), Lifetime = NR(0.8, 1.8), Rate = 10, Speed = NR(2, 6), SpreadAngle = Vector2.new(40, 40), Drag = 2, Enabled = true }))
		end
	end
	if m.dust then for _, e in m.dust do e.Rate = v > 5 and not m.dead and math.min(v * 0.5, 26) or 0 end end
	local q = m.lost
	if q and not q.rest then
		dt = math.min(dt, 0.05)
		q.t += dt
		q.v += V(0, -35, 0) * dt
		local p = q.cf.Position + q.v * dt
		local g = Ground.height(p.X, p.Z) + 1.2
		if p.Y < g and q.v.Y < 0 then
			p = V(p.X, g, p.Z) Fx.shake = math.max(Fx.shake or 0, math.clamp(1 - (p - cam.CFrame.Position).Magnitude / 90, 0, 1))
			if q.v.Y > -14 then q.rest = true else q.v = q.v * V(0.35, -0.22, 0.35) q.w *= 0.25 end
		end
		q.cf = CFrame.new(p) * CFrame.fromEulerAnglesXYZ(q.w.X * dt, q.w.Y * dt, q.w.Z * dt) * q.cf.Rotation
		local parts, cfs = {}, {}
		for _, e in m.view.parts.turret do table.insert(parts, e.p) table.insert(cfs, q.cf * e.o) end
		for _, e in m.view.parts.gun do table.insert(parts, e.p) table.insert(cfs, q.cf * q.gun * e.o) end
		if q.mg then for _, e in m.view.parts.mg do table.insert(parts, e.p) table.insert(cfs, q.cf * q.mg * e.o) end end
		workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		for _, z in m.box do if z.name == "turret" then z.p.CFrame = q.cf * z.at end end
	end
end
return MFx
