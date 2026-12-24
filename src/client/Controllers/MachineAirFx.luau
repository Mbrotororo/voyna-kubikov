-- Авиация на экране у всех: ракеты и бомбы, пламя из сопел, следы с крыльев, винты, шасси, ловушки, оторванные крылья, падение.
local RS = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")
local Air = require(RS.Shared.Air)
local Cat = require(RS.Shared.Catalog)
local Ground = require(RS.Shared.Ground)
local Parts = require(RS.Shared.GunParts)
local Art = require(RS.Shared.AirArt)
local Fx = require(script.Parent.GunFx)
local Snd = require(script.Parent.GunSound)
local MFx = require(script.Parent.MachineFx)
local View = require(script.Parent.MachineView)
local A = { seeds = {}, shells = {}, all = nil } -- seeds: летящие ракеты по номеру выстрела, all: вся техника (ставит MachineWorld)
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
local pieces = {} -- оторванные крылья, хвосты и винты, пока летят и лежат
-- сколько подвесок ещё висит: пустые ракеты и бомбы пропадают, трубы блоков остаются
-- ракеты, которые лежат на пусковой открыто (куски msl1, msl2…): выпущенные пропадают, после зарядки появляются
local function rounds(m)
	if m.msl then return m.msl end
	local n = 0
	for _, l in m.view.parts do for it in l do local k = it.n and it.n:match("^msl(%d+)_") if k then n = math.max(n, tonumber(k)) end end end
	m.msl = n
	return n
end
local function exposed(m)
	local n = rounds(m)
	if n == 0 then return end
	local w = m.c.guns[1]
	local out = (m.gone or 0) * n / (w.salvo or w.ammo[1]) + 0.01 -- сколько кусков уже улетело
	for _, l in m.view.parts do for it, e in l do local k = it.n and it.n:match("^msl(%d+)_") if k then e.p.Transparency = tonumber(k) <= out and 1 or 0 end end end
end
function A.fired(m)
	if rounds(m) == 0 then return end
	local w = m.c.guns[1]
	m.gone = (m.gone or 0) + 1
	exposed(m)
	if w.salvo and m.gone >= w.salvo then task.delay(w.reload * 0.9, function() if not m.dead then m.gone = 0 exposed(m) end end) end
end
function A.hang(m)
	if not m.c.air then
		if rounds(m) > 0 and not m.c.guns[1].salvo and m.ammo then m.gone = m.c.guns[1].ammo[1] - (m.ammo[1][1] or 0) exposed(m) end
		return
	end
	for it, e in m.view.parts.hull or {} do
		if it.arm and not e.p:GetAttribute("lost") then e.p.Transparency = Air.hung(m.c, m.ammo, m.broken, it.arm) and 0 or 1 end
	end
end
-- можно ли попасть в подвеску j: она висит и крыло под ней на месте
function A.there(m, j)
	if not m.armP then m.armP = {} for it, e in m.view.parts.hull or {} do if it.arm then m.armP[it.arm] = e.p end end end
	local p = m.armP[j]
	return p ~= nil and not p:GetAttribute("lost") and (Air.hung(m.c, m.ammo, m.broken, j))
end
-- подвеску подорвали: пропадает и с машины, и с оторванного крыла
function A.burst(m, j)
	A.hang(m)
	for _, q in pieces do
		if q.m ~= m then continue end
		for i = #q.list, 1, -1 do local e = q.list[i] if e.arm == j then Fx.boom(e.p.Position, 4) e.p:Destroy() table.remove(q.list, i) end end
	end
end
-- откуда уходит следующая: точка подвески или отсек в брюхе
function A.pylon(m, g)
	local w = m.c.guns[g]
	local at = {}
	for _, j in w.at do if not (m.broken and m.broken[j]) then table.insert(at, j) end end
	local gone = w.ammo[1] / math.max(#w.at, 1) * #at - (m.ammo[g][1] or 0)
	if #at == 0 then gone = w.ammo[1] - (m.ammo[g][1] or 0) end
	if w.from then local q = w.from[gone % #w.from + 1] return m.cf * CFrame.new(q[1] * 0.357, q[2] * 0.357, q[3] * 0.357) end -- трубы вылеплены на самой машине
	local a = #at > 0 and m.spec.arms[at[gone % #at + 1]]
	return m.cf * (a and CFrame.new(a[2], a[3] - 1.2, a[4]) or CFrame.new((gone % 2 - 0.5) * 2, m.c.mid - (m.c.big and 4 or 2.4), 0))
end
local function body(kind, rocket)
	if rocket then
		local p = bit(V(0.26, 0.26, 2.6), C3(70, 74, 62)) p.Material = Enum.Material.Metal
		return p
	end
	local h = Air.Hang[kind]
	kind = h and h.like or kind
	local q = require(RS.Shared.Machines["arms.data"])[kind]
	local own = (kind == "nuke" or kind == "tsar") and RS.MachineArt:FindFirstChild(kind) -- ядерная бомба лежит отдельно, своей моделью
	local src = own and own:FindFirstChildOfClass("MeshPart") or q and RS.MachineArt.arms:FindFirstChild(q[1])
	if not src then return bit(V(0.8, 0.8, 5), C3(96, 100, 92)) end
	local p = src:Clone()
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	if own then p.Size = p.Size * 1.25 end
	return p
end

-- пуск. vel: скорость носителя, tg: номер цели, onHit только у того, кто пустил
function A.launch(m, g, s, from, dir, seed, vel, tg, seq_, onHit, skip)
	local w = m.c.guns[g]
	local sh = w.shells[s]
	vel = vel or Vector3.zero
	local top = sh.v * Cat.M
	local b = { pos = from, from = from, body = body(w.hang or w.body, sh.rocket), g = { id = "air", kind = "launch" }, skip = skip, own = m.id, mine = onHit ~= nil, onHit = onHit, seq = seq_, sh = sh, seed = seed, tg = tg, chase = onHit ~= nil }
	if sh.nuke then
		b.vel, b.drop, b.life = vel - V(0, 6, 0), 1, 60
		b.guide = function(q, dt) return Air.chute(q.vel, dt) end
		b.fuse = function(q, d) return q.pos.Y + d.Y < Ground.height(q.pos.X, q.pos.Z) + Air.LOW end
		b.onHit = nil b.mine = false -- взрыв считает сервер
		require(script.Parent.MachineChute).bomb(b.body, sh.tsar and 2.6 or 1.5, function() return b.vel end)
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
				local t = q.tg and A.all and not w.dome and A.all[q.tg]
				if w.dome then -- перехватчик гонится за снарядом
					local e = q.tg and A.shells[q.tg]
					if e and Fx.bullets[e] then want = e.pos + e.vel * ((e.pos - q.pos).Magnitude / v) - q.pos end
				elseif t and not t.dead then
					local p = t.cf.Position + V(0, t.c.mid or 4, 0)
					local go = (p - q.pos).Magnitude / v
					want = p + (t.vel or t.cf.LookVector * (t.v or 0)) * go * 0.95 - q.pos
				end
			end
			if want and q.t > 0.22 and want.Magnitude > 1 then
				local ang = math.acos(math.clamp(d:Dot(want.Unit), -1, 1))
				if sh.vls and not q.laid and (ang < 0.3 and q.t > 0.6 or q.t > 3) then q.laid = true end
				local early = sh.vls and not q.laid -- пуск вверх: сначала столбом, потом медленно и круто ложится на цель
				if ang > 1.9 and q.tg and not early then q.tg = nil -- проскочила
				elseif ang > 1e-4 and not (early and q.t < 0.55) then d = d:Lerp(want.Unit, math.min(math.rad(early and 190 or sh.turn) * dt / ang, 1)).Unit end
			end
			if sh.vls and not q.laid then v = math.min(v, 95 * Cat.M) end
			return d * v
		end
		-- взрыватель: рядом с целью или ловушкой
		b.fuse = function(q, d)
			if q.decoy then return (q.decoy - q.pos).Magnitude < 9 + d.Magnitude end
			if w.dome then
				local e = q.tg and A.shells[q.tg]
				if not e or not Fx.bullets[e] then return q.t > 1 end -- цель уже сбита или упала
				local k = math.clamp((e.pos - q.pos):Dot(d) / math.max(d:Dot(d), 1e-6), 0, 1)
				if (q.pos + d * k - e.pos).Magnitude > 9 + e.vel.Magnitude * 0.02 then return false end
				q.pos += d * k return true
			end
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
	if b.drop then -- сколько падать: по высоте
		local h = math.max(from.Y - Ground.height(from.X, from.Z), 4)
		local v0 = -b.vel.Y
		b.fallT = sh.nuke and 9 or (-v0 + math.sqrt(math.max(v0 * v0 + 2 * Air.DROP * h, 0))) / Air.DROP
	end
	Fx.shot(b)
	if sh.bomb then Snd.at(from, "clank", 200, 0.7, 40) else Snd.gun(m, w, from, m.fly ~= nil, sh.rocket and "small" or "big") end
	if not sh.bomb then Fx.backblast(CFrame.lookAt(from, from + dir), sh.rocket and 3 or 6) end
	return b
end
-- снаряд с взрывателем: рвётся, когда проходит рядом с вражеским самолётом или вертолётом
function A.close(q, d, side, near)
	for _, t in A.all or {} do
		if not t.c.air or t.dead or t.side == side then continue end
		local p = t.cf.Position + V(0, t.c.mid or 4, 0)
		local k = math.clamp((p - q.pos):Dot(d) / math.max(d:Dot(d), 1e-6), 0, 1)
		if (q.pos + d * k - p).Magnitude < near + (t.c.big and 9 or 0) then q.pos += d * k return true end
	end
	return false
end
-- откуда выходит ракета наземной установки: трубы по очереди, места сняты с модели
function A.tube(m, bs, n)
	local t = m.c.tubes
	if not t then return bs.gun end
	local q = t[(n - 1) % #t + 1]
	local at = m.c.bay or "gun" -- у «Тора» ячейки стоят в башне и со стволом не поднимаются
	for _, pt in m.spec.parts do if pt.name == at then return bs[at] * CFrame.new((q - pt.pivot) * m.spec.cell) end end
	return bs.gun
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
	Snd.at(cf.Position, "flare", 330, 1, 80) Snd.at(cf.Position, "flare", 260, 1.15, 80, 0.14)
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
local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude
local show
local LOST = { wingL = true, wingR = true, tail = true, rotor = true, trotor = true, nose = true }
-- какой части принадлежит место p (стады от середины машины)
local function side(m, id, p)
	if id == "tail" then return p.Z > m.c.len * 0.3 end
	if id == "nose" then return p.Z < m.c.len * -0.2 and math.abs(p.X) < m.c.wing * 0.15 end
	return (p.X < 0) == (id == "wingL") and math.abs(p.X) > m.c.wing * 0.15 and p.Z < m.c.len * 0.34
end
-- кубики оторванной части пропадают из сетки (или возвращаются после ремонта), чтобы пули летели мимо, а дыры не рисовались в пустоте
local function clear(m, id, back)
	if id == "rotor" or id == "trotor" then return end
	local pt, s = m.spec.parts[1], m.spec.cell
	local b, src = pt.b, back and Cat.spec(m.kind).parts[1].b.v
	local o = pt.at - pt.pivot + V(0.5, 0.5, 0.5)
	for z = 0, b.nz - 1 do for x = 0, b.nx - 1 do
		if not side(m, id, V((x + o.X) * s, 0, (z + o.Z) * s)) then continue end
		for y = 0, b.ny - 1 do local i = x + b.nx * (z + b.nz * y) buffer.writeu8(b.v, i, src and buffer.readu8(src, i) or 0) end
	end end
end
-- рваный край на месте отрыва: обшивка рассыпается на кубики
local function tear(m, id)
	if id == "rotor" or id == "trotor" then return end
	local pt, s = m.spec.parts[1], m.spec.cell
	local b = pt.b
	local o = pt.at - pt.pivot + V(0.5, 0.5, 0.5)
	local list = {}
	local wing = id == "wingL" or id == "wingR"
	local at = wing and math.floor((id == "wingL" and -1 or 1) * m.c.wing * 0.15 / s - o.X) or math.floor((id == "tail" and 0.3 or -0.2) * m.c.len / s - o.Z)
	for y = 0, b.ny - 1 do for q = 0, (wing and b.nz or b.nx) - 1 do
		local x, z = wing and at or q, wing and q or at
		if x < 0 or z < 0 or x >= b.nx or z >= b.nz or buffer.readu8(b.v, x + b.nx * (z + b.nz * y)) == 0 then continue end
		local p = V((x + o.X) * s, (y + o.Y) * s, (z + o.Z) * s)
		if wing and p.Z < m.c.len * 0.34 or not wing and math.abs(p.X) < m.c.wing * 0.15 then table.insert(list, p) end
	end end
	if #list == 0 then return end
	table.sort(list, function(a, c) return (wing and a.Z or a.X) < (wing and c.Z or c.X) end)
	for k = 1, 3 do
		local p = list[math.clamp(math.floor(#list * (k * 2 - 1) / 6) + 1, 1, #list)]
		local w = m.cf * p
		local dir = wing and -m.cf.UpVector or (m.cf.RightVector * (k - 2) - m.cf.UpVector * 0.6).Unit
		View.hit(m.view, "hull", w - dir * 1.2, dir, 2.4, math.max(1.5, s * 1.5), m.id * 31 + k)
	end
end
A.tear = tear
local function ofPart(m, id)
	local r = {}
	for it, e in m.view.parts.hull or {} do
		local p = e.o.Position
		local ok
		if id == "rotor" then ok = it.spin and it.spin.axis == "y" elseif id == "trotor" then ok = it.spin and it.spin.axis == "x"
		elseif it.spin or it.src == "jet" or it.n and it.n:match("^gear") then ok = false
		else ok = side(m, id, p) end
		if ok then e.arm = it.arm table.insert(r, e) end
	end
	return r
end
function A.lose(m, id, gone, quiet, push, keep)
	if not LOST[id] then return end
	m.off = m.off or {}
	if not gone then for _, e in m.off[id] or {} do e.p.Transparency = 0 e.p:SetAttribute("lost", nil) end m.off[id] = nil clear(m, id, true) A.hang(m) return end
	if m.off[id] then return end
	if not quiet then tear(m, id) end
	local list = ofPart(m, id)
	m.off[id] = list
	clear(m, id)
	if #list == 0 then return end
	local mid = Vector3.zero
	for _, e in list do mid += e.o.Position end
	mid /= #list
	local pv = m.cf * CFrame.new(mid)
	local q = { c = m.c, m = m, cf = pv, list = {}, v = (push or (m.vel or m.cf.LookVector * (m.v or 0)) * 0.8 + V(0, 8, 0)) + pv.RightVector * math.sign(mid.X) * 14 * (math.abs(mid.X) > 2 and 1 or 0), life = keep or 16, w = V(math.random() * 4 - 2, math.random() * 3 - 1.5, (mid.X < 0 and 1 or -1) * (2 + math.random() * 3)), t = 0 }
	for _, e in list do
		if not quiet and e.p.Transparency < 1 then
			local c = e.p:Clone() c.Parent = Fx.home
			table.insert(q.list, { p = c, arm = e.arm, o = CFrame.new(mid):Inverse() * e.o })
		end
		e.p.Transparency = 1 e.p:SetAttribute("lost", true)
	end
	if quiet or #q.list == 0 then return end
	local a = Instance.new("Attachment") a.Parent = q.list[1].p
	emit(a, { Texture = SMOKE, Color = CS(C3(40, 36, 32), C3(110, 104, 98)), Size = seq(0, 2, 1, 9), Transparency = seq(0, 0.3, 1, 1), Lifetime = NR(1.5, 3), Rate = 40, Speed = NR(0, 2), Enabled = true })
	emit(a, { Texture = FIRE, Color = CS(C3(255, 220, 140), C3(220, 80, 20)), Size = seq(0, 2.4, 1, 0.5), Lifetime = NR(0.2, 0.5), Rate = 50, Speed = NR(0, 3), LightEmission = 0.9, LightInfluence = 0, Enabled = true })
	if not push then Fx.boom(pv.Position, 4) end
	MFx.chips(pv.Position, V(0, 1, 0), 24, m.c)
	table.insert(pieces, q)
	return q
end

-- ---------- гибель ----------
-- сбит в воздухе: падает и крутится, пока сервер не скажет, где упал
function A.fall(m, vel)
	local r = Random.new(m.id * 7)
	m.fall = { v = vel, w = V(r:NextNumber(-0.7, 0.2), r:NextNumber(-0.6, 0.6), (r:NextNumber() < 0.5 and -1 or 1) * r:NextNumber(1.2, 3)), t = 0 }
end
-- удар о землю или дом: взрыв, крылья, хвост и нос отлетают, корпус горит и проезжает по земле
function A.ground(m, p, vel)
	vel = vel or m.fall and m.fall.v or V(0, 0, 0)
	m.fall = nil
	local l = m.cf.LookVector * V(1, 0, 1)
	l = l.Magnitude > 0.1 and l.Unit or V(0, 0, -1)
	local floor = Ground.height(p.X, p.Z) - m.c.mid * 0.35
	Snd.at(p, "crash", 700, 0.85, 200)
	local wall = p.Y > floor + m.c.mid + 7 -- врезался в дом, а не в землю
	local at = V(p.X, math.max(p.Y, floor), p.Z)
	m.cf = CFrame.lookAt(at, at + l) * CFrame.Angles(-0.12, 0, (m.id % 5 - 2) * 0.09)
	m.to.cf = m.cf
	show(m, true)
	local go = vel * V(1, 0, 1)
	if go.Magnitude > 130 then go = go.Unit * 130 end
	if wall then go *= -0.08 end
	local r = Random.new(m.id * 13)
	local fast = vel.Magnitude > 26
	local far = (at - cam.CFrame.Position).Magnitude
	local bits = {}
	for _, id in m.c.kind == "heli" and { "rotor", "trotor", "tail" } or { "wingL", "wingR", "tail", "nose" } do
		if not fast and id ~= "rotor" and r:NextNumber() < 0.6 then continue end
		local q = A.lose(m, id, true, false, go * r:NextNumber(0.3, 0.75) + V(r:NextNumber(-9, 9), r:NextNumber(12, 26), r:NextNumber(-9, 9)), 40)
		if q then table.insert(bits, q) end
	end
	-- корпус смят: дыры в носу и в боку
	for k = 1, 3 do
		local a = m.cf * V(r:NextNumber(-1, 1), m.c.mid + 3, (k - 2) * m.c.len * 0.1)
		View.hit(m.view, "hull", a, (m.cf * V(0, m.c.mid - 1, (k - 2) * m.c.len * 0.12) - a).Unit, 3, math.max(1.6, m.spec.cell * 1.7), m.id * 7 + k)
	end
	m.v = 0 m.vel = nil
	m.skid = { v = go * 0.55 + V(0, wall and 2 or 5, 0), w = r:NextNumber(-1.4, 1.4), floor = floor }
	local top = at + V(0, 3, 0)
	Fx.boom(top, m.c.big and 26 or 15)
	MFx.chips(top, V(0, 1, 0), 60, m.c)
	if go.Magnitude > 10 then MFx.chips(top, (go.Unit + V(0, 0.5, 0)).Unit, 30, m.c) end
	Fx.shake = math.max(Fx.shake or 0, math.clamp(2 * (1 - far / 340), 0, 2))
	for k, q in bits do -- топливо и боекомплект рвутся следом
		if far < 900 and r:NextNumber() < 0.6 then task.delay(0.25 + k * 0.3 + r:NextNumber() * 0.3, function() Fx.boom(q.cf.Position, m.c.big and 9 or 6) end) end
	end
	if not wall then
		local s = bit(V(m.c.len * 0.9, 0.1, m.c.len * 0.9), C3(0, 0, 0)) s.Transparency = 1 s.CFrame = CFrame.new(at.X, floor + m.c.mid * 0.35 + 0.02, at.Z) * CFrame.Angles(0, m.id, 0)
		local d = Instance.new("Decal") d.Face = Enum.NormalId.Top d.Texture = img("soot") d.Color3 = C3(20, 18, 16) d.Parent = s
		s.Parent = Fx.home Debris:AddItem(s, 60)
	end
end

-- ---------- каждый кадр ----------
local G = V(0, -34, 0)
local LONG, RINGS = 14, 10 -- длина пламени в радиусах сопла и сколько в нём колец
local function make(m)
	local root = m.box[1]
	local f = { jets = {}, tips = {} }
	m.airfx = f
	for _, j in m.c.jets do
		local r = j[2]
		local function att(z) local a = Instance.new("Attachment") a.CFrame = root.at:Inverse() * CFrame.new(j[1] + V(0, 0, z)) * CFrame.Angles(0, -math.pi / 2, 0) a.Parent = root.p return a end -- ось X назад, вдоль струи
		-- диски поперёк струи: сзади видно нутро сопла и ромбы, а не край плоской картинки
		local function disc(name, z, size, tr, e)
			local p = att(z * r)
			return emit(p, { Texture = "rbxassetid://" .. string.format("%d", Art[name]), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Right, Speed = NR(0.02), LockedToPart = true, Lifetime = NR(0.1), Rate = 0, Rotation = NR(0), Size = NS(size * r * 2), Transparency = NS(tr), LightEmission = e, LightInfluence = 0, RotSpeed = NR(0), Enabled = true })
		end
		local blue = m.c.flame == "blue"
		local N = blue and "nozzleb" or "nozzle"
		local l = Instance.new("PointLight") l.Color, l.Range, l.Brightness, l.Enabled = blue and C3(90, 130, 255) or C3(255, 140, 80), r * 6, 0, false l.Parent = att(1.2 * r)
		-- круглые кольца вдоль струи: каждое стоит на своём месте поперёк потока
		local rings, puffs = {}, {}
		for q = 1, RINGS do
			local u = q / RINGS
			local e = disc("halo", 0.2 + (q - 0.6) * LONG * 0.92 / RINGS, 0.98 + u * 0.14, 0, 0.2)
			e.Color = CS(blue and C3(150, 190, 255):Lerp(C3(56, 84, 226), math.min(u * 1.6, 1)) or C3(255, 172, 104):Lerp(C3(216, 116, 94), math.min(u * 1.5, 1)))
			rings[q] = e
			local b = disc("halo", 0.2 + (q - 0.1) * LONG * 0.92 / RINGS, 1.0 + u * 0.16, 0, 0.2) -- круглый клуб между кольцами, чтобы и сбоку был столб
			b.Orientation = Enum.ParticleOrientation.FacingCamera b.Color = e.Color
			puffs[q] = b
		end
		table.insert(f.jets, { r = r, light = l, rings = rings, puffs = puffs,
			core = disc(N, -0.45, 0.7, 0, 0), smoke = m.c.smoky and emit(att(r * 2), { Texture = SMOKE, Color = CS(C3(58, 54, 50), C3(120, 116, 112)), Size = seq(0, r * 0.9, 1, r * 4.5), Transparency = seq(0, 0.82, 0.4, 0.88, 1, 1), Lifetime = NR(1.2, 2.1), Rate = 0, Speed = NR(0, 2), EmissionDirection = Enum.NormalId.Right, RotSpeed = NR(-20, 20), Enabled = true }) or nil })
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
function show(m, up)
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
	if m.skid then
		local q = m.skid
		q.v += V(0, -34, 0) * dt
		local p = m.cf.Position + q.v * dt
		local fl = Ground.height(p.X, p.Z) - m.c.mid * 0.35
		local down = p.Y <= fl
		if down then
			p = V(p.X, fl, p.Z)
			local k = math.exp(-2.1 * dt)
			q.v = V(q.v.X * k, math.max(-q.v.Y * 0.25, 0), q.v.Z * k)
			q.w *= k
		end
		m.cf = CFrame.new(p) * CFrame.Angles(0, q.w * dt, 0) * m.cf.Rotation
		m.to.cf = m.cf
		m.dirty = true
		if down and q.v.Magnitude < 1 then m.skid = nil end
	end
	if m.dead then
if not f.off then f.off = true for _, j in f.jets do j.light.Enabled, j.core.Rate = false, 0 for n, e in j.rings do e.Rate = 0 j.puffs[n].Rate = 0 end if j.smoke then j.smoke.Rate = 0 end end end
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
	-- огонь на каждом уровне тяги свой: тлеет, светится, короткий факел, полный форсаж
	local thr = me and me.thr or crew and (m.to.myaw or 0) or 0 -- у чужих тягу присылает сервер
	m.thrNow = thr
	local E = m.mods
	local away = (m.cf.Position - cam.CFrame.Position).Magnitude
	local far = away > 900
	-- вентиляторы за входами: раскручиваются на малом газу, на полном сливаются в круг
	local alive = (E.engine or 0) > 0 or (E.engineL or 0) > 0 or (E.engineR or 0) > 0
	m.fanv = (m.fanv or 0) + ((alive and crew and 7 + 38 * thr or 0) - (m.fanv or 0)) * math.min(dt * 0.7, 1)
	if m.fanv > 0.1 then m.view.fan += m.fanv * dt if away < 260 then m.dirty = true end end
	for i, j in f.jets do
		local live = E.engine and E.engine > 0 or (E.engineL or 0) > 0 and i % 2 == 1 or (E.engineR or 0) > 0 and i % 2 == 0
		local t = live and thr or 0
		j.t = (j.t or 0) + (t - (j.t or 0)) * math.min(dt * 5, 1)
		local lit = m.c.burner and math.clamp((j.t - 0.55) / 0.45, 0, 1) or 0
		local from = m.cf * m.c.jets[i][1] - cam.CFrame.Position
		local along = lit > 0 and math.abs(from.Unit:Dot(m.cf.LookVector)) or 0 -- смотрим вдоль струи: кольца стоят друг за другом, каждое делаем прозрачнее
		local step = math.floor(j.t * 40 + 0.5) + math.floor(along ^ 4 * 12 + 0.5) * 100 + (far and 10000 or 0)
		if j.step ~= step then
			j.step = step
			local q = math.clamp(j.t, 0, 1)
			j.core.Rate = q > 0.02 and 20 or 0
			j.core.Transparency = NS(math.clamp(0.86 - q * 1.05, 0, 1))
			j.core.Brightness = 0.55 + q * 0.75
			j.core.Color = CS(C3(214, 84, 60):Lerp(C3(255, 255, 255), math.clamp(q * 1.5 - 0.35, 0, 1)))
			local thin = (1 - 0.62 * along ^ 4) * (0.6 + 0.4 * lit)
			for n, e in j.rings do
				local a = math.clamp(lit * (RINGS + 2) - n + 1, 0, 1) -- сколько колец уже горит
				local on = a > 0 and not far and 20 or 0
				local w = (1 - n / (RINGS + 1.5)) ^ 0.9
				e.Rate, j.puffs[n].Rate = on, on
				e.Transparency = NS(1 - a * (0.06 + 0.5 * w) * thin)
				j.puffs[n].Transparency = NS(1 - a * 0.4 * w * thin)
			end
			if j.smoke then j.smoke.Rate = q > 0.05 and lit < 0.3 and h > 8 and 34 or 0 end
			j.light.Enabled = lit > 0.02
		end
		if lit > 0.02 then j.light.Brightness = (1.6 + math.noise(os.clock() * 23, 2, i)) * lit end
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
			local was = q.cf.Position
			local p = was + q.v * dt
			local g = Ground.height(p.X, p.Z) + 1
			rp.FilterDescendantsInstances = { Fx.home, cam }
			local h = q.t > 0.15 and q.v.Magnitude > 6 and workspace:Raycast(was, p - was, rp)
			if h and h.Normal.Y < 0.6 then p = was q.v = (q.v - 1.35 * q.v:Dot(h.Normal) * h.Normal) * 0.4 q.w *= 0.5 end
			if p.Y < g then
				p = V(p.X, g, p.Z)
				q.v = V(q.v.X * 0.72, math.abs(q.v.Y) > 7 and -q.v.Y * 0.32 or 0, q.v.Z * 0.72)
				q.w *= 0.55
				if q.v.Magnitude > 9 then MFx.chips(p, V(0, 1, 0), 3, q.c) end
			end
			q.cf = CFrame.new(p) * CFrame.fromEulerAnglesXYZ(q.w.X * dt, q.w.Y * dt, q.w.Z * dt) * q.cf.Rotation
			if p.Y <= g and q.v.Magnitude < 2.5 then q.rest = true local _, y = q.cf:ToOrientation() q.cf = CFrame.new(p.X, g - 0.6, p.Z) * CFrame.Angles(0.08, y, 0.12) end
			for _, e in q.list do e.p.CFrame = q.cf * e.o end
		end
		if q.t > q.life then table.remove(pieces, i) for _, e in q.list do e.p:Destroy() end end
	end
end)
return A
