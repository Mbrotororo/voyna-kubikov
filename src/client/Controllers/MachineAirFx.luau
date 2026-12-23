-- Авиация на экране у всех: ракеты и бомбы, пламя из сопел, следы с крыльев, винты, шасси, ловушки, оторванные крылья, падение.
local RS = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")
local Air = require(RS.Shared.Air)
local Cat = require(RS.Shared.Catalog)
local Ground = require(RS.Shared.Ground)
local Parts = require(RS.Shared.GunParts)
local Art = require(RS.Shared.AirArt)
local Fx = require(script.Parent.GunFx)
local A = { seeds = {}, all = nil } -- seeds: летящие ракеты по номеру выстрела, all: вся техника (ставит MachineWorld)
local V, C3 = Vector3.new, Color3.fromRGB
local NS, CS, NR = NumberSequence.new, ColorSequence.new, NumberRange.new
local SMOKE, FIRE = "rbxasset://textures/particles/smoke_main.dds", "rbxasset://textures/particles/fire_main.dds"
local cam = workspace.CurrentCamera
local function img(n) return "rbxassetid://" .. string.format("%d", Parts.fx[n]) end
local function seq(...) local t, r = { ... }, {} for i = 1, #t, 2 do table.insert(r, NumberSequenceKeypoint.new(t[i], t[i + 1])) end return NS(r) end
local function emit(parent, d) local e = Instance.new("ParticleEmitter") e.Enabled = false e.LightInfluence = 1 e.Rotation = NR(0, 360) for k, v in d do e[k] = v end e.Parent = parent return e end
local function bit(size, color)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size = size p.Color = color
	return p
end
A.emit, A.seq, A.img, A.bit = emit, seq, img, bit

-- ---------- подвески ----------
-- сколько подвесок ещё висит: пустые ракеты и бомбы пропадают, трубы блоков остаются
function A.hang(m)
	if not m.c.air then return end
	local list = {}
	for it, e in m.view.parts.hull or {} do if it.arm then list[it.arm] = e.p end end
	for i, g in m.c.guns do
		if not g.hang or #g.at == 0 or g.shells[1].rocket then continue end
		local n = #g.at
		local per = g.ammo[1] / n
		local gone = g.ammo[1] - (m.ammo and m.ammo[i] and m.ammo[i][1] or 0)
		for k, j in g.at do
			local off = math.floor((gone + n - k) / n) >= per
			local p = list[j]
			if p and not p:GetAttribute("lost") then p.Transparency = off and 1 or 0 end
		end
	end
end
-- откуда уходит следующая: точка подвески или отсек в брюхе
function A.pylon(m, g)
	local w = m.c.guns[g]
	local gone = w.ammo[1] - (m.ammo[g][1] or 0)
	local a = #w.at > 0 and m.spec.arms[w.at[gone % #w.at + 1]]
	return m.cf * (a and CFrame.new(a[2], a[3] - 1.2, a[4]) or CFrame.new((gone % 2 - 0.5) * 2, m.c.mid - (m.c.big and 4 or 2.4), 0))
end
local function body(kind, rocket)
	if rocket then
		local p = bit(V(0.26, 0.26, 2.6), C3(70, 74, 62)) p.Material = Enum.Material.Metal
		return p
	end
	local q = require(RS.Shared.Machines["arms.data"])[kind == "nuke" and "fab500" or kind]
	local src = q and RS.MachineArt.arms:FindFirstChild(q[1])
	if not src then return bit(V(0.8, 0.8, 5), C3(96, 100, 92)) end
	local p = src:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	if kind == "nuke" then p.Size = p.Size * 2.1 end
	return p
end

-- пуск. vel: скорость носителя, tg: номер цели, onHit только у того, кто пустил
function A.launch(m, g, s, from, dir, seed, vel, tg, seq_, onHit, skip)
	local w = m.c.guns[g]
	local sh = w.shells[s]
	vel = vel or Vector3.zero
	local top = sh.v * Cat.M
	local b = { pos = from, from = from, body = body(w.hang, sh.rocket), g = { id = "air", kind = "launch" }, skip = skip, own = m.id, mine = onHit ~= nil, onHit = onHit, seq = seq_, sh = sh, seed = seed, tg = tg }
	if sh.nuke then
		b.vel, b.drop, b.life = vel - V(0, 6, 0), 1, 60
		b.guide = function(q, dt) return Air.chute(q.vel, dt) end
		b.fuse = function(q, d) return q.pos.Y + d.Y < Ground.height(q.pos.X, q.pos.Z) + Air.LOW end
		b.onHit = nil b.mine = false -- взрыв считает сервер
	elseif sh.bomb then
		b.vel, b.drop, b.life = vel - V(0, 4, 0), Air.DROP, 24
		if sh.seek == "beam" then b.guide = function(q, dt)
			local v1 = q.vel - V(0, Air.DROP * dt, 0)
			local aim = q.aim and q.aim()
			if not aim or q.t < 0.4 then return v1 end
			local t = math.max((q.pos.Y - aim.Y) / math.max(-v1.Y, 20), 0.25)
			local want = V(aim.X - q.pos.X, 0, aim.Z - q.pos.Z) / t
			local d = want - V(v1.X, 0, v1.Z)
			local k = 85 * dt
			return v1 + (d.Magnitude > k and d.Unit * k or d)
		end end
	elseif sh.rocket then b.vel, b.life = vel * 0.6 + dir * top, 6
	else
		b.vel, b.life = vel + dir * 40, sh.reach / top + 3
		b.guide = function(q, dt)
			-- сначала падает с подвески, потом разгоняется и доворачивает
			local v = math.min(q.vel.Magnitude + top * 1.7 * dt, math.max(top, vel.Magnitude * 1.1))
			local d = q.vel.Unit
			local want = nil
			if q.decoy then want = q.decoy - q.pos
			elseif sh.seek == "beam" then
				local aim, eye = q.aim and q.aim()
				if aim then
					local l = (aim - eye).Unit
					local far = (q.pos - eye):Dot(l) + 60
					want = (far < (aim - eye).Magnitude and eye + l * far or aim) - q.pos
				end
			else
				local t = q.tg and A.all and A.all[q.tg]
				if t and not t.dead then
					local p = t.cf.Position + V(0, t.c.mid or 4, 0)
					local go = (p - q.pos).Magnitude / v
					want = p + (t.vel or t.cf.LookVector * (t.v or 0)) * go * 0.95 - q.pos
				end
			end
			if want and q.t > 0.22 and want.Magnitude > 1 then
				local ang = math.acos(math.clamp(d:Dot(want.Unit), -1, 1))
				if ang > 1.9 and q.tg then q.tg = nil -- проскочила
				elseif ang > 1e-4 then d = d:Lerp(want.Unit, math.min(math.rad(sh.turn) * dt / ang, 1)).Unit end
			end
			return d * v
		end
		-- взрыватель: рядом с целью или ловушкой
		b.fuse = function(q, d)
			if q.decoy then return (q.decoy - q.pos).Magnitude < 9 + d.Magnitude end
			local t = q.tg and A.all and A.all[q.tg]
			if not t or not t.c.air then return false end
			local p = t.cf.Position + V(0, t.c.mid or 4, 0)
			local k = math.clamp((p - q.pos):Dot(d) / d:Dot(d), 0, 1)
			local near = (q.pos + d * k - p).Magnitude
			if near < sh.r * 0.8 + 3 + (t.c.big and 10 or 0) then q.pos += d * k return true end
			return false
		end
		A.seeds[seed] = b
	end
	Fx.shot(b)
	if not sh.bomb then Fx.backblast(CFrame.lookAt(from, from + dir), sh.rocket and 3 or 6) end
	return b
end
function A.decoy(seed, pos) local b = A.seeds[seed] if b then b.decoy = pos b.tg = nil end end
-- ракеты, которые летят в эту машину: сколько стадов до ближайшей
function A.threat(id, pos)
	local best, who = nil, nil
	for s, b in A.seeds do
		if not Fx.bullets[b] then A.seeds[s] = nil continue end
		if b.tg == id then local d = (b.pos - pos).Magnitude if not best or d < best then best, who = d, b end end
	end
	return best, who
end

-- ---------- ловушки ----------
local flares = {}
function A.flare(m)
	local cf = m.cf * CFrame.new(0, m.c.mid - 2, m.c.len * 0.25)
	local vel = m.vel or m.cf.LookVector * (m.v or 0)
	for i = 1, 4 do
		local p = bit(V(0.7, 0.7, 0.7), C3(255, 238, 190)) p.Shape = Enum.PartType.Ball p.Material = Enum.Material.Neon p.Position = cf.Position p.Parent = Fx.home
		emit(p, { Texture = img("glow"), Color = CS(C3(255, 240, 200), C3(255, 150, 60)), Size = seq(0, 7, 1, 2), Transparency = seq(0, 0.2, 1, 1), Lifetime = NR(0.08, 0.14), Rate = 60, Speed = NR(0), LightEmission = 1, LightInfluence = 0, Brightness = 5, Enabled = true })
		emit(p, { Texture = SMOKE, Color = CS(C3(236, 232, 224)), Size = seq(0, 0.8, 1, 5), Transparency = seq(0, 0.25, 1, 1), Lifetime = NR(1.4, 2.6), Rate = 60, Speed = NR(0, 1), LightInfluence = 1, Enabled = true })
		if i % 2 == 0 then local l = Instance.new("PointLight") l.Color = C3(255, 220, 160) l.Range = 50 l.Brightness = 4 l.Parent = p end
		table.insert(flares, { p = p, pos = cf.Position, v = vel * 0.75 + cf.RightVector * (i < 3 and -1 or 1) * (18 + i % 2 * 16) - V(0, 14 + i % 2 * 6, 0), t = -(i % 2) * 0.12 })
	end
end
-- облако пара над крылом при резком рывке (кобра)
function A.vapor(m)
	local root = m.box[1]
	for _, x in { -0.3, -0.12, 0.12, 0.3 } do
		local a = Instance.new("Attachment") a.CFrame = root.at:Inverse() * CFrame.new(m.c.wing * x, m.c.mid + 1.2, m.c.len * (0.02 + math.abs(x) * 0.25)) a.Parent = root.p
		local e = emit(a, { Texture = SMOKE, Color = CS(C3(250, 252, 255)), Size = seq(0, 2, 0.4, 6.5, 1, 9), Transparency = seq(0, 0.55, 0.4, 0.72, 1, 1), Lifetime = NR(0.35, 0.7), Rate = 70, Speed = NR(4, 10), SpreadAngle = Vector2.new(60, 60), LightInfluence = 0.8, RotSpeed = NR(-30, 30), VelocityInheritance = 0.75, Enabled = true })
		task.delay(1.0, function() e.Enabled = false end) Debris:AddItem(a, 2)
	end
end
-- ---------- оторванные куски ----------
local pieces = {}
local LOST = { wingL = true, wingR = true, tail = true, rotor = true, trotor = true }
local function ofPart(m, id)
	local r = {}
	for it, e in m.view.parts.hull or {} do
		local p = e.o.Position
		local ok
		if id == "rotor" then ok = it.spin and it.spin.axis == "y" elseif id == "trotor" then ok = it.spin and it.spin.axis == "x"
		elseif it.spin or it.n and it.n:match("^gear") then ok = false
		elseif id == "tail" then ok = p.Z > m.c.len * 0.3
		else ok = (p.X < 0) == (id == "wingL") and math.abs(p.X) > m.c.wing * 0.15 and p.Z < m.c.len * 0.34 end
		if ok then table.insert(r, e) end
	end
	return r
end
function A.lose(m, id, gone, quiet)
	if not LOST[id] then return end
	m.off = m.off or {}
	if not gone then for _, e in m.off[id] or {} do e.p.Transparency = 0 e.p:SetAttribute("lost", nil) end m.off[id] = nil A.hang(m) return end
	if m.off[id] then return end
	local list = ofPart(m, id)
	m.off[id] = list
	if #list == 0 then return end
	local mid = Vector3.zero
	for _, e in list do mid += e.o.Position end
	mid /= #list
	local pv = m.cf * CFrame.new(mid)
	local q = { cf = pv, list = {}, v = (m.vel or m.cf.LookVector * (m.v or 0)) * 0.8 + pv.RightVector * math.sign(mid.X) * 14 + V(0, 8, 0), w = V(math.random() * 4 - 2, math.random() * 3 - 1.5, (mid.X < 0 and 1 or -1) * (2 + math.random() * 3)), t = 0 }
	for _, e in list do
		if not quiet and e.p.Transparency < 1 then
			local c = e.p:Clone() c.Parent = Fx.home
			table.insert(q.list, { p = c, o = CFrame.new(mid):Inverse() * e.o })
		end
		e.p.Transparency = 1 e.p:SetAttribute("lost", true)
	end
	if quiet or #q.list == 0 then return end
	local a = Instance.new("Attachment") a.Parent = q.list[1].p
	emit(a, { Texture = SMOKE, Color = CS(C3(40, 36, 32), C3(110, 104, 98)), Size = seq(0, 2, 1, 9), Transparency = seq(0, 0.3, 1, 1), Lifetime = NR(1.5, 3), Rate = 40, Speed = NR(0, 2), Enabled = true })
	emit(a, { Texture = FIRE, Color = CS(C3(255, 220, 140), C3(220, 80, 20)), Size = seq(0, 2.4, 1, 0.5), Lifetime = NR(0.2, 0.5), Rate = 50, Speed = NR(0, 3), LightEmission = 0.9, LightInfluence = 0, Enabled = true })
	Fx.boom(pv.Position, 4)
	table.insert(pieces, q)
end

-- ---------- гибель ----------
-- сбит в воздухе: падает и крутится, пока сервер не скажет, где упал
function A.fall(m, vel)
	local r = Random.new(m.id * 7)
	m.fall = { v = vel, w = V(r:NextNumber(-0.7, 0.2), r:NextNumber(-0.6, 0.6), (r:NextNumber() < 0.5 and -1 or 1) * r:NextNumber(1.2, 3)), t = 0 }
end
function A.ground(m, p)
	m.fall = nil
	local l = m.cf.LookVector * V(1, 0, 1)
	l = l.Magnitude > 0.1 and l.Unit or V(0, 0, -1)
	local at = V(p.X, math.max(p.Y, Ground.height(p.X, p.Z)) - m.c.mid * 0.35, p.Z)
	m.cf = CFrame.lookAt(at, at + l) * CFrame.Angles(-0.12, 0, (m.id % 5 - 2) * 0.09)
	m.v = 0 m.vel = nil
	m.to.cf = m.cf
	Fx.boom(at + V(0, 4, 0), m.c.big and 20 or 12)
	Fx.shake = math.max(Fx.shake or 0, math.clamp(1.6 * (1 - (at - cam.CFrame.Position).Magnitude / 260), 0, 1.6))
end

-- ---------- каждый кадр ----------
local G = V(0, -34, 0)
local function make(m)
	local root = m.box[1]
	local f = { jets = {}, tips = {} }
	m.airfx = f
	for _, j in m.c.jets do
		local r = j[2]
		local function att(z) local a = Instance.new("Attachment") a.CFrame = root.at:Inverse() * CFrame.new(j[1] + V(0, 0, z)) * CFrame.Angles(0, -math.pi / 2, 0) a.Parent = root.p return a end -- ось X назад, вдоль струи
		local L = r * 15
		local a, b, c = att(-0.25 * r), att(L), att(L * 1.12)
		local function beam(name, to, w, e, z)
			local q = Instance.new("Beam")
			q.Attachment0, q.Attachment1, q.Texture, q.TextureMode, q.TextureLength, q.TextureSpeed = a, to, "rbxassetid://" .. string.format("%d", Art[name]), Enum.TextureMode.Stretch, 1, 0
			q.FaceCamera, q.LightInfluence, q.LightEmission, q.Segments, q.CurveSize0, q.CurveSize1, q.ZOffset = true, 0, e, 1, 0, 0, z
			q.Width0, q.Width1, q.Transparency, q.Enabled = w, w, NS(0), false
			q.Parent = root.p
			return q
		end
		-- диски поперёк струи: сзади видно нутро сопла и ромбы, а не край плоской картинки
		local function disc(name, z, size, tr, e)
			local p = att(z * r)
			return emit(p, { Texture = "rbxassetid://" .. string.format("%d", Art[name]), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Right, Speed = NR(0.02), LockedToPart = true, Lifetime = NR(0.09, 0.12), Rate = 0, Size = NS(size * r * 2), Transparency = seq(0, tr + 0.25, 0.3, tr, 0.7, tr, 1, tr + 0.25), LightEmission = e, LightInfluence = 0, RotSpeed = NR(0), Enabled = true })
		end
		local l = Instance.new("PointLight") l.Color, l.Range, l.Brightness, l.Enabled = C3(255, 150, 70), r * 7, 0, false l.Parent = att(1.2 * r)
		table.insert(f.jets, { r = r, plume = beam("plume", b, r * 1.9, 0.4, 0.1), sheath = beam("sheath", c, r * 2.25, 0.25, 0), light = l, k = 0,
			hot = { disc("burner", 0.12, 0.96, 0, 0.6), disc("shock", 1.7, 0.9, 0.3, 0.5), disc("shock", 3.2, 0.8, 0.45, 0.5), disc("shock", 4.7, 0.66, 0.6, 0.5), disc("shock", 6.2, 0.5, 0.72, 0.5) },
			dry = disc("burner", -0.2, 0.8, 0.62, 0.3), smoke = m.c.smoky and emit(att(r * 2), { Texture = SMOKE, Color = CS(C3(58, 54, 50), C3(120, 116, 112)), Size = seq(0, r * 0.9, 1, r * 4.5), Transparency = seq(0, 0.82, 0.4, 0.88, 1, 1), Lifetime = NR(1.2, 2.1), Rate = 0, Speed = NR(0, 2), EmissionDirection = Enum.NormalId.Right, RotSpeed = NR(-20, 20), Enabled = true }) or nil })
	end
	if m.c.kind == "plane" then
		for _, s in { -1, 1 } do
			local at = V(s * m.c.wing * 0.47, m.c.mid + 0.4, m.c.len * 0.12)
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.CFrame, b.CFrame = root.at:Inverse() * CFrame.new(at), root.at:Inverse() * CFrame.new(at + V(0, 0.35, 0))
			a.Parent, b.Parent = root.p, root.p
			local t = Instance.new("Trail") t.Attachment0, t.Attachment1 = a, b t.Lifetime = 1.4 t.FaceCamera = true t.LightInfluence = 0.6 t.Color = CS(C3(244, 246, 250)) t.Transparency = seq(0, 0.45, 1, 1) t.WidthScale = seq(0, 0.6, 1, 2.6) t.Enabled = false t.Parent = root.p
			table.insert(f.tips, t)
		end
	end
end
local function show(m, up)
	if m.gearUp == up then return end
	m.gearUp = up
	for it, e in m.view.parts.hull or {} do if it.n and it.n:match("^gear") then e.p.Transparency = up and 1 or 0 end end
end
-- thr и g известны только у своей машины, у чужих прикидываем по скорости
function A.step(m, dt)
	if not m.airfx then make(m) end
	local f = m.airfx
	local h = m.cf.Y - Ground.height(m.cf.X, m.cf.Z)
	local crew = (m.seats[1] or 0) ~= 0
	local me = m.fly
	if m.fall then
		local q = m.fall
		q.t += dt
		q.v += V(0, -20, 0) * dt
		m.cf = CFrame.new(m.cf.Position + q.v * dt) * m.cf.Rotation * CFrame.Angles(q.w.X * dt, q.w.Y * dt, q.w.Z * dt)
		if q.v.Magnitude > 20 then local l = CFrame.lookAt(Vector3.zero, q.v) m.cf = CFrame.new(m.cf.Position) * m.cf.Rotation:Lerp(l * CFrame.Angles(0, 0, q.t * q.w.Z), math.min(dt * 0.8, 1)) end
		if q.t > 14 then m.fall = nil end
		m.dirty = true
	end
	if m.dead then
		if f.thr ~= 0 then f.thr = 0 for _, j in f.jets do j.plume.Enabled, j.sheath.Enabled, j.light.Enabled, j.dry.Rate = false, false, false, 0 for _, e in j.hot do e.Rate = 0 end if j.smoke then j.smoke.Rate = 0 end end end
		for _, t in f.tips do t.Enabled = false end
		return
	end
	if m.c.kind == "heli" then
		local go = crew and (m.mods.rotor or 1) > 0
		m.spin = math.clamp((m.spin or (h > 6 and 1 or 0)) + (go and dt / 2.2 or -dt / 5), 0, 1)
		if me then m.spin = me.spin end
		if m.spin > 0 then m.view.rotor += m.spin * 21 * dt m.dirty = true end
		show(m, h > 14)
		return
	end
	show(m, h > 11)
	local thr = me and me.thr or crew and (math.abs(m.v or 0) > 4 and 0.85 or 0.25) or 0
	local E = m.mods
	local key = thr * 8 + ((E.engine or 0) > 0 and 4 or 0) + ((E.engineL or 0) > 0 and 2 or 0) + ((E.engineR or 0) > 0 and 1 or 0)
	if f.thr ~= key then
		f.thr = key
		for i, j in f.jets do
			local live = E.engine and E.engine > 0 or (E.engineL or 0) > 0 and i % 2 == 1 or (E.engineR or 0) > 0 and i % 2 == 0
			j.live, j.burn = live and thr > 0.02, live and m.c.burner and thr > 0.8
			for q, e in j.hot do e.Rate = j.burn and (q == 1 and 34 or 26) or 0 end
			j.dry.Rate = j.live and not j.burn and 26 or 0
			if j.smoke then j.smoke.Rate = j.live and not j.burn and h > 8 and 34 or 0 end
		end
	end
	-- пламя разгорается и дрожит
	for i, j in f.jets do
		j.k += ((j.burn and 1 or 0) - j.k) * math.min(dt * 6, 1)
		local on = j.k > 0.03
		if j.plume.Enabled ~= on then j.plume.Enabled, j.sheath.Enabled = on, on end
		j.light.Enabled = on
		if on then
			local n = os.clock() * 31 + i * 7
			local w = 1 + math.noise(n, i * 3.7) * 0.22 + (math.random() - 0.5) * 0.1
			j.plume.Attachment1.CFrame = CFrame.new(j.plume.Attachment0.CFrame.Position + j.plume.Attachment0.CFrame.RightVector * j.r * 15 * j.k * (0.94 + math.noise(n * 0.7, 5, i) * 0.16)) * j.plume.Attachment0.CFrame.Rotation
			j.plume.Width0, j.plume.Width1 = j.r * 1.9 * w, j.r * 1.7 * w
			j.sheath.Width0, j.sheath.Width1 = j.r * 2.25, j.r * 2.5 * (2 - w)
			j.plume.Brightness, j.sheath.Brightness = 1.5 + math.random() * 0.35, 1.1 + math.random() * 0.25
			j.light.Brightness = (3 + math.random()) * j.k
		end
	end
	local turn = me and math.abs(me.g or 1) > 2.6 or not me and math.abs(m.v or 0) > 200 and (m.bank or 0) > 0.5
	for _, t in f.tips do t.Enabled = h > 12 and turn end
end
game:GetService("RunService").Heartbeat:Connect(function(dt)
	dt = math.min(dt, 0.1)
	for i = #flares, 1, -1 do
		local q = flares[i]
		q.t += dt
		if q.t > 0 then
			q.v = q.v * math.exp(-0.7 * dt) + V(0, -16, 0) * dt
			q.pos += q.v * dt
			q.p.Position = q.pos
		end
		if q.t > 3.4 or q.pos.Y < Ground.height(q.pos.X, q.pos.Z) then
			table.remove(flares, i)
			q.p.Transparency = 1
			for _, e in q.p:GetChildren() do if e:IsA("ParticleEmitter") then e.Enabled = false else e:Destroy() end end
			Debris:AddItem(q.p, 3)
		end
	end
	for i = #pieces, 1, -1 do
		local q = pieces[i]
		q.t += dt
		if not q.rest then
			q.v = q.v * math.exp(-0.35 * dt) + G * dt
			local p = q.cf.Position + q.v * dt
			local g = Ground.height(p.X, p.Z) + 1
			q.cf = CFrame.new(p) * CFrame.fromEulerAnglesXYZ(q.w.X * dt, q.w.Y * dt, q.w.Z * dt) * q.cf.Rotation
			if p.Y < g then q.rest = true local _, y = q.cf:ToOrientation() q.cf = CFrame.new(p.X, g - 0.4, p.Z) * CFrame.Angles(0.06, y, 0.1) end
			for _, e in q.list do e.p.CFrame = q.cf * e.o end
		end
		if q.t > 16 then table.remove(pieces, i) for _, e in q.list do e.p:Destroy() end end
	end
end)
return A
