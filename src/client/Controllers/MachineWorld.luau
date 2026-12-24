-- Вся техника у игрока: рисует, двигает чужие машины плавно, ловит пули и снаряды, показывает пробоины, гусеницы, пожар, гибель.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Ups = require(game:GetService("ReplicatedStorage").Shared.Ups)
local Mech = require(RS.Shared.Mech)
local Ground = require(RS.Shared.Ground)
local View = require(script.Parent.MachineView)
local Fx = require(script.Parent.GunFx)
local Snd = require(script.Parent.GunSound)
local MFx = require(script.Parent.MachineFx)
local Tracks = require(script.Parent.MachineTracks)
local A = require(script.Parent.MachineAirFx)
-- mine: машину веду я (место считает MachineDrive), own: я внутри, hold: чем кручу (main или mg), ownGun: мои стволы
local MW = { order = 52, All = {}, mine = nil, own = nil, hold = nil, ownGun = {}, onEvent = nil }
local V = Vector3.new
local cam = workspace.CurrentCamera
local All = MW.All
local home
A.all = All
MW.Seeds = A.shells -- снаряды и ракеты в полёте по номеру выстрела: их может сбить перехватчик

local function own(spec) -- у каждой машины своя сетка кубиков: в ней появляются дыры
	local s = table.clone(spec) s.parts = {}
	for i, pt in spec.parts do
		local q = table.clone(pt) local b = table.clone(pt.b)
		b.v = buffer.create(buffer.len(pt.b.v)) buffer.copy(b.v, 0, pt.b.v)
		q.b = b s.parts[i] = q
	end
	return s
end
local function add(d)
	if All[d.id] or not Cat.By[d.kind] then return end
	local c = Ups.machine(d.kind, d.up)
	local spec = own(Cat.spec(d.kind))
	local v = View.build(spec)
	local m = { id = d.id, kind = d.kind, c = c, side = d.side, spec = spec, view = v, cf = d.cf, yaw = d.yaw, pitch = d.pitch, myaw = d.myaw, mpitch = d.mpitch, back = 0, v = 0, to = { cf = d.cf, yaw = d.yaw, pitch = d.pitch, myaw = d.myaw, mpitch = d.mpitch, t = os.clock() }, mods = d.mods, dead = nil, seats = d.seats, ammo = d.ammo, broken = d.broken, grids = {}, off = {}, dirty = true }
	for _, pt in spec.parts do m.grids[pt.name] = pt.b.v end
	v.model.Name = "Машина" .. d.id v.model.Parent = home
	-- невидимые коробки, чтобы по машине ходили и в неё упирались
	m.box = {}
	for i, pt in spec.parts do
		if pt.name == "gun" or pt.name == "mg" then continue end
		local p = Instance.new("Part")
		p.Anchored = true p.Transparency = 1 p.CanQuery = false p.CanTouch = false p.CastShadow = false
		local top = pt.name == "hull" and (spec.art and c.kind ~= "tank" and 19 or 13.5) or pt.b.ny * 0.55 -- высота коробки
		local low = pt.name == "hull" and spec.art and -pt.at.Y or 0
		if c.air then -- авиация: коробка только вокруг фюзеляжа, под крылом можно ходить
			local h = c.kind == "heli" and 9 or c.big and 9 or 4
			p.Size = V(c.kind == "heli" and 7 or c.big and 9 or 3.4, h, c.len * (c.kind == "heli" and 0.5 or 0.86))
			p.Parent = home
			m.box[i] = { p = p, name = pt.name, at = CFrame.new(0, c.kind == "heli" and 5.4 or c.mid, 0) }
			continue
		end
		p.Size = V(pt.b.nx * 0.86, top, pt.b.nz * (pt.name == "hull" and 0.88 or 0.6)) * spec.cell
		p.Parent = home
		m.box[i] = { p = p, name = pt.name, at = CFrame.new((pt.at + V(pt.b.nx / 2, low + top / 2, pt.b.nz / 2) - pt.pivot) * spec.cell) }
	end
	All[d.id] = m
	m.fl = d.fl
	MW.place(m)
	if c.air then
		for _, q in { "wingL", "wingR", "tail", "rotor", "trotor" } do if (m.mods[q] or 1) <= 0 then A.lose(m, q, true, true) end end
		A.hang(m)
	elseif m.ammo then A.hang(m) end
	m.marks = {}
	for _, r in d.marks or {} do table.insert(m.marks, { r[3], r[4] }) View.hit(v, r[3], (Mech.bases(spec, m)[r[3]]) * r[4], Mech.bases(spec, m)[r[3]]:VectorToWorldSpace(r[5]), r[6], r[7], r[8]) end
	for _, q in { "trackL", "trackR" } do if (m.mods[q] or 1) <= 0 then MW.track(m, q == "trackL", true) end end
	m.atom = d.atom
	if d.noGun then MFx.gunOff(m, true, true) end
	if d.dead then MFx.wreck(m, d.dead, 1, true) m.dead = d.dead end
	if d.fire then m.onFire = true MFx.fire(m, true) end
end
function MW.place(m)
	local v = m.view
	v.turn.turret = CFrame.Angles(0, m.yaw, 0)
	v.turn.gun = CFrame.Angles(m.pitch, 0, 0) * CFrame.new(0, 0, m.back * m.spec.cell)
	v.turn.mg = CFrame.Angles(0, m.myaw, 0) * CFrame.Angles(m.mpitch, 0, 0)
	if not m.lost then View.place(v, m.cf) end
	local b = Mech.bases(m.spec, m)
	for _, q in m.box do q.p.CFrame = b[q.name] * q.at end
end
function MW.pose(m) return { cf = m.cf, yaw = m.yaw, pitch = m.pitch, myaw = m.myaw, mpitch = m.mpitch, back = 0 } end

-- первая машина на пути: для пуль, снарядов и прицела
function MW.ray(from, to, skip)
	local best, bm = nil, nil
	local d = to - from
	local dd = d:Dot(d)
	for id, m in All do
		if id == skip then continue end
		local reach = m.spec.reach
		if reach and dd > 0 then -- машина далеко от пути пули: позу не считаем
			local c = m.cf.Position - from
			if (c - d * math.clamp(c:Dot(d) / dd, 0, 1)).Magnitude > reach + 9 then continue end
		end
		local h = Mech.ray(m.spec, m.grids, MW.pose(m), from, to)
		if h and (not best or h.t < best.t) then best, bm = h, m end
		if m.c.air then
			local a = Mech.arms(m.spec, m.cf, from, to, function(j) return A.there(m, j) end)
			if a and (not best or a.t < best.t) then best, bm = a, m end
		end
	end
	return bm, best
end
-- убрать или вернуть ленту гусеницы (у колёсной машины одно колесо)
function MW.track(m, left, gone)
	local v = m.view
	local pt = m.spec.parts[1]
	local key = left and "L" or "R"
	if gone then
		m.off[key] = {}
		for it, e in v.parts.hull do
			if m.spec.art then -- новая модель: лента это отдельный кусок, у колёсной пропадает переднее колесо
				local w = it.spin
				if it.k == "mesh" and (m.c.kind == "tank" and it.n:match("^trk" .. key) or w and w.steer and w.z < -15 and (w.side < 0) == left) then table.insert(m.off[key], e.p) e.p.Transparency = 1 e.p.CastShadow = false end
				continue
			end
			local mid = (it.x0 + it.x1) / 2 - pt.b.nx / 2
			if (mid < 0) ~= left or math.abs(mid) < (m.c.kind == "tank" and 10 or 6) then continue end
			local mz = (it.z0 + it.z1) / 2
			local hit = m.c.kind == "tank" and Mech.TRACK[it.m % 64] and it.y0 < 11 and not it.wheel or m.c.kind ~= "tank" and it.k == "cyl" and it.a == 1 and mz < pt.b.nz * 0.32 and it.y0 < 9
			if hit then table.insert(m.off[key], e.p) e.p.Transparency = 1 e.p.CastShadow = false end
		end
	else
		for _, p in m.off[key] or {} do p.Transparency = 0 p.CastShadow = true end
		m.off[key] = nil
	end
	if m.spec.art and m.c.kind == "tank" then Tracks.cut(v, key, gone == true) end
end

-- углы башни и пулемёта подтягиваются к серверным, кроме тех, что крутит сам игрок (MW.hold)
local function turn(m, to, k): number
	local big = 0
	local function near(a, b) local d = (b - a + math.pi) % (2 * math.pi) - math.pi big = math.max(big, math.abs(d)) return a + d * k end
	if not (MW.own == m and MW.hold == "main") then m.yaw = m.c.arc and m.yaw + (to.yaw - m.yaw) * k or near(m.yaw, to.yaw) big = math.max(big, math.abs(to.yaw - m.yaw), math.abs(to.pitch - m.pitch)) m.pitch += (to.pitch - m.pitch) * k end
	if not (MW.own == m and MW.hold == "mg") then m.myaw = near(m.myaw, to.myaw) big = math.max(big, math.abs(to.mpitch - m.mpitch)) m.mpitch += (to.mpitch - m.mpitch) * k end
	return big
end
local E = {}
local siren -- сирена перед ядерным ударом
MW.E = E
function E.new(d) add(d) end
function E.gone(id) local m = All[id] if m then Snd.quiet(m) All[id] = nil MFx.clear(m) m.view.model:Destroy() for _, q in m.box do q.p:Destroy() end end end
function E.seat(id, list) local m = All[id] if m then m.seats = list end end
function E.mods(id, mods) local m = All[id] if m then m.mods = mods end end
function E.mark(id, part, lp, ld, deep, r, seed)
	local m = All[id] if not m then return end
	local b = Mech.bases(m.spec, MW.pose(m))[part]
	if not b then return end
	local pos, dir = b * lp, b:VectorToWorldSpace(ld)
	if seed == 0 then Fx.armor(pos, -dir, dir, r > 0.3) end
	local n = View.hit(m.view, part, pos - dir * 0.3, dir, deep, r, seed)
	if n > 0 then MFx.chips(pos, -dir, math.min(n, 26), m.c) table.insert(m.marks, { part, lp }) end -- пробоина: её видно и на схеме
	if r > 0.6 then MFx.smokeHole(m, part, lp) end
end
function E.era(id, part, lp, ld, seed)
	local m = All[id] if not m then return end
	local b = Mech.bases(m.spec, MW.pose(m))[part]
	local pos, dir = b * lp, b:VectorToWorldSpace(ld)
	View.hit(m.view, part, pos, dir, 0.3, 0.5, 0) -- блок защиты сработал: на его месте выжженное пятно
	Fx.boom(pos - dir * 0.6, 2) MFx.chips(pos, -dir, 22, m.c)
end
function E.rico(pos, out, kind)
	Fx.armor(pos, out, out, kind ~= "mg")
	Fx.shot({ pos = pos + out * 0.6, from = pos, vel = out * (kind == "mg" and 900 or 1700), g = { id = "rico", kind = "shell" }, skip = { Fx.home, cam }, reach = 700, tracer = true, fat = kind ~= "mg" and 0.22 or 0.06, noMachine = true })
end
function E.track(id, left, gone, at)
	local m = All[id] if not m then return end
	MW.track(m, left, gone)
	if gone then Snd.at(at, "clank", 420, 0.6, 60) MFx.belt(m, left) Fx.armor(at, V(0, 1, 0), V(0, -1, 0), true) else MFx.beltOff(m, left) end
end
function E.dead(id, how, seed, vel)
	local m = All[id] if not m then return end
	m.dead = how MFx.fire(m, false) MFx.wreck(m, how, seed, false, m.c.air and vel ~= nil)
	if m.c.air then if vel then A.fall(m, vel) elseif how == "crash" then A.ground(m, m.to.cf.Position, m.vel or m.cf.LookVector * (m.v or 0)) MW.place(m) end end
end
function E.crash(id, p, v) local m = All[id] if m then MFx.char(m) A.ground(m, p, v) MW.place(m) end end
function E.lose(id, part, gone) local m = All[id] if not m then return end if part == "gun" then MFx.gunOff(m, gone) else A.lose(m, part, gone) end end
-- динамическую броню сдуло волной: блоки рвутся по всему корпусу
function E.bare(id, seed)
	local m = All[id] if not m then return end
	m.bare = true
	local r = Random.new(seed)
	for _, pt in m.spec.parts do
		if pt.name ~= "hull" and pt.name ~= "turret" then continue end
		local b, at = pt.b, {}
		for x = 0, b.nx - 1, 3 do for y = 0, b.ny - 1, 2 do for z = 0, b.nz - 1, 3 do
			if Mech.ERA[buffer.readu8(b.v, x + b.nx * (z + b.nz * y)) % 64] then table.insert(at, V(x + 0.5, y + 0.5, z + 0.5)) end
		end end end
		for i = 1, math.min(7, #at) do
			local p = at[r:NextInteger(1, #at)]
			local d = (V(b.nx / 2, b.ny * 0.3, b.nz / 2) - p).Unit
			local sd = r:NextInteger(1, 1e6)
			task.delay(r:NextNumber(0, 0.5), function()
				if All[id] ~= m or m.lost then return end
				local cf = Mech.bases(m.spec, MW.pose(m))[pt.name]
				local pos, dir = cf * ((p + pt.at - pt.pivot) * m.spec.cell), cf:VectorToWorldSpace(d)
				View.hit(m.view, pt.name, pos, dir, 0.3, 1, sd, true)
				Fx.boom(pos - dir * 0.6, 1.6) MFx.chips(pos, -dir, 12, m.c)
			end)
		end
	end
end
-- отбросило взрывом: летит от a к b дугой высотой up за t секунд, крутится и кренится
function E.toss(id, a, b, up, t)
	local m = All[id] if not m then return end
	m.toss = { a = a, b = b, up = up, t = t, t0 = os.clock(), roll = (id % 2 == 0 and 1 or -1) * (0.5 + id % 5 * 0.12) }
	m.to = { cf = b, yaw = m.yaw, pitch = m.pitch, myaw = m.myaw, mpitch = m.mpitch, t = os.clock() + t } m.v = 0
end
local function fly(m) -- кадр полёта; в конце пыль и удар
	local q = m.toss
	local k = math.min((os.clock() - q.t0) / q.t, 1)
	local mid = q.a.Position:Lerp(q.b.Position, k) + V(0, q.up * 4 * k * (1 - k), 0)
	m.cf = CFrame.new(mid) * q.a.Rotation:Lerp(q.b.Rotation, k) * CFrame.Angles(math.sin(k * math.pi) * q.roll * 0.6, 0, math.sin(k * math.pi) * q.roll)
	if k >= 1 then
		m.toss = nil m.cf = q.b
		Snd.at(q.b.Position, "clank", 500, 0.9, 60) MFx.thud(q.b.Position)
		if m == MW.own then Fx.shake = math.max(Fx.shake or 0, 1.4) end
	end
	MW.place(m)
end
function E.atom(id, on) local m = All[id] if m then m.atom = on or nil if MW.onAtom then MW.onAtom(m, on) end end end
function E.flare(id, n) local m = All[id] if m then m.fl = n A.flare(m) end end
function E.decoy(seed, p) A.decoy(seed, p) end
-- тревоги: ядерный удар и «Гроза». На экране отсчёт ближайшей, сирена молчит, когда ждать больше нечего
MW.alarms = {}
local function calm(seed)
	for i = #MW.alarms, 1, -1 do local q = MW.alarms[i] if seed ~= nil and q.seed == seed or q.at < os.clock() - 0.2 then table.remove(MW.alarms, i) end end
	if #MW.alarms == 0 and siren then siren:Destroy() siren = nil end
end
-- перехватчик сбил снаряд: пропадает у всех
function E.cut(seed, pos)
	local b = MW.Seeds[seed]
	MW.Seeds[seed] = nil
	calm(seed)
	if b and Fx.bullets[b] then pos = b.pos Fx.cut(b) end
	Fx.boom(pos, 4)
end
function E.puff(pos) Fx.boom(pos, 3) end
function E.siren(at, side, t, _, what, seed)
	calm()
	table.insert(MW.alarms, { at = os.clock() + t, what = what or "nuke", seed = seed })
	table.sort(MW.alarms, function(a, b) return a.at < b.at end)
	if not siren or not siren.Parent then siren = Snd.loop(nil, "siren", 230, 1) end
	if MW.onSiren then MW.onSiren() end
	task.delay(t + 3, calm)
end
function E.nuke(at, side, tsar) for i, q in MW.alarms do if q.what == "nuke" then table.remove(MW.alarms, i) break end end calm() require(script.Parent.MachineNuke).blow(at, tsar) end
-- подвеска j взорвалась под крылом (или на обломках)
function E.hang(id, j, ammo)
	local m = All[id] if not m then return end
	m.broken = m.broken or {} m.broken[j] = true m.ammo = ammo
	A.burst(m, j)
	if MW.onEvent then MW.onEvent("ammo", id, ammo) end
end
function E.load(id, ammo, fl, broken) local m = All[id] if not m then return end m.ammo = ammo m.fl = fl m.broken = broken A.hang(m) if MW.onEvent then MW.onEvent("ammo", id, ammo) end end
function E.fire(id, on) local m = All[id] if m then m.onFire = on MFx.fire(m, on) end end
function E.shot(id, g, s, from, dir, seed, vel, tg, far)
	local m = All[id] if not m or MW.own == m and MW.ownGun[g] then return end
	MW.shot(m, g, s, from, dir, seed, nil, nil, vel, tg, far)
	if m.c.guns[g].hang and m.ammo and m.ammo[g] then m.ammo[g][s] = math.max((m.ammo[g][s] or 0) - 1, 0) A.hang(m) end
end
function E.shots(l) for _, q in l do E.shot(table.unpack(q)) end end -- пулемёты приходят пачкой
-- выстрел виден всем: снаряд, огонь, пыль, откат
function MW.shot(m, g, s, from, dir, seed, seq, onHit, vel, tg, far) -- far: на какую дальность взят прицел пушки
	local w = m.c.guns[g]
	local skip = MW.skip or { Fx.home, cam, home } MW.skip = skip
	if g == 1 and not m.c.air and not w.mg then A.fired(m) end
	if w.hang or w.sam then
		if w.sam and g == 1 then m.back = math.max(m.back, w.back or 0) end
		local b = A.launch(m, g, s, from, dir, seed, vel, tg, seq, onHit, skip)
		MW.Seeds[seed] = b
		return b
	end
	local sh = w.shells[s]
	local mz = Mech.muzzle(m.spec, MW.pose(m))
	if w.twin then mz = mz * CFrame.new((seed % 2 * 2 - 1) * w.twin * 0.357, 0, 0) end -- спаренные стволы бьют по очереди
	if w.roof then mz = Mech.roof(m.spec, MW.pose(m)) or mz elseif m.c.air then mz = CFrame.lookAt(mz.Position, mz.Position + dir) elseif w.mg and not w.big then mz = mz * CFrame.new(0.9, 0.1, 6) end
	local heavy = not w.mg
	if g == 1 then m.back = math.max(m.back, w.back or 0) end
	local tow = sh.kind == "atgm"
	local b = { pos = from, from = mz.Position, reach = (sh.max or 2000) * Cat.M, vel = dir * sh.v * Cat.M, g = { id = tow and "tow" or m.kind, kind = tow and "launch" or "shell" }, skip = skip, own = m.id, mine = onHit ~= nil, onHit = onHit, cal = heavy and 4 or w.big and (sh.r > 0 and 3 or 2) or 1, fire = w.big and sh.r > 0, seq = seq, sh = sh,
		tracer = heavy or w.big and seed % (sh.r > 0 and 3 or 2) == 0 or seed % 3 == 0, fat = heavy and 0.3 or w.big and 0.1 or nil, color = sh.kind == "he" and Color3.fromRGB(255, 170, 90) or sh.kind == "ap" and Color3.fromRGB(255, 236, 190) or nil }
	if heavy and not tow then local T b.vel, b.grav, T = Cat.launch(sh, dir, far) b.life = T * 1.6 + 1.5 b.lob = far ~= nil and far < 0 b.T = T end
	b.seed = seed
	if w.salvo then -- реактивный снаряд: своё тело, огонь и дымный след
		b.g = { id = "mlrs", kind = "launch" } b.tracer, b.fat = nil, nil
		b.body = A.bit(V(sh.cal * 0.0357, sh.cal * 0.0357, sh.cal * 0.45), Color3.fromRGB(74, 78, 64)) b.body.Material = Enum.Material.Metal
	end
	if sh.near then b.fuse = function(q, d) return A.close(q, d, m.side, sh.near) end end -- рвётся рядом с самолётом
	if heavy or tow then MW.Seeds[seed] = b end
	Fx.shot(b)
	Snd.gun(m, w, mz.Position, m == MW.mine, (tow or w.salvo) and "big")
	if tow then Fx.backblast(mz, 7) elseif not w.salvo then MFx.blast(mz, heavy and 1 or w.big and 0.32 or 0.15, heavy and Ground.height(mz.X, mz.Z)) end
	if m.c.air then return b end
	if w.big and seed % 2 == 0 then Fx.shell("rifle", 2, mz * CFrame.new(0.5, 0, 9), mz.RightVector * 9 + V(0, 5, 0)) end
	return b
end

local turnN = 0
function MW.start()
	home = Instance.new("Folder") home.Name = "Техника" home.Parent = workspace
	MW.home = home
	local ev = RS:WaitForChild("Machine")
	local early, ready = {}, false
	local function run(kind, ...) if E[kind] then E[kind](...) elseif MW.onEvent then MW.onEvent(kind, ...) end end
	ev.OnClientEvent:Connect(function(...) if ready then run(...) else table.insert(early, { ... }) end end)
	RS:WaitForChild("MachinePos").OnClientEvent:Connect(function(b)
		Cat.unpack(b, function(id, cf, yaw, pitch, v, myaw, mpitch)
			local m = All[id]
			if m and m.c.air and m ~= MW.mine then -- скорость чужого самолёта: по двум последним местам
				local dtm = os.clock() - m.to.t
				if dtm > 0.02 and dtm < 0.6 then m.vel = (m.vel or Vector3.zero):Lerp((cf.Position - m.to.cf.Position) / math.max(dtm, 1 / 16), 0.45) elseif dtm >= 0.6 then m.vel = Vector3.zero end
				m.bank = (cf.LookVector - m.to.cf.LookVector).Magnitude * 8
			end
			if m then m.to = { cf = cf, yaw = yaw, pitch = pitch, myaw = myaw, mpitch = mpitch, t = os.clock() } if m ~= MW.mine then m.v = v end end
		end)
	end)
	task.spawn(function()
		for _, d in RS:WaitForChild("MachineList"):InvokeServer() do add(d) task.wait() end
		ready = true
		for _, e in early do run(table.unpack(e)) end
	end)
	Fx.extra = function(b, d, far)
		if b.noMachine then return nil end
		local L = d.Magnitude
		if L < 1e-3 then return nil end
		local m, h = MW.ray(b.pos, b.pos + d, b.own)
		if m and h.t * L <= far then return { Position = h.pos, Normal = h.n, Distance = h.t * L, mc = m.id, part = h.part, cell = h.cell } end
		return nil
	end
	task.spawn(function() while task.wait(3) do for _, l in { MW.Seeds, A.seeds } do for k, b in l do if not Fx.bullets[b] then l[k] = nil end end end end end)
	Run:BindToRenderStep("machines", Enum.RenderPriority.Camera.Value - 2, function(dt)
		local k = 1 - math.exp(-11 * dt)
		turnN += 1
		local eye = cam.CFrame.Position
		Tracks.pick(All, MW.mine, eye, math.tan(math.rad(cam.FieldOfView / 2)) / 0.7, dt)
		for _, m in All do
			local v = m.v or 0
			if m.c.air then A.step(m, dt)
			elseif m.spec.art and math.abs(v) > 0.3 and not m.lost then -- катки крутятся; гусеница с одной стороны стоит, если сбита
				local w = m.lastYaw and ((select(2, m.cf:ToOrientation()) - m.lastYaw + math.pi) % (2 * math.pi) - math.pi) / dt or 0
				m.wy = (m.wy or 0) + (math.clamp(w, -2, 2) - (m.wy or 0)) * math.min(dt * 6, 1)
				for i, s in { -1, 1 } do m.view.roll[i] += Tracks.slow(m.view, (v - s * -m.wy * 4.6) * dt) end
				if m.c.kind ~= "tank" then m.view.steer = math.clamp(m.wy * 22 / math.max(math.abs(v), 8) * math.sign(v), -0.5, 0.5) end
				m.dirty = true
			end
			m.lastYaw = select(2, m.cf:ToOrientation())
			if m.back > 0 then m.back = math.max(0, m.back - dt * (m.back > 1.5 and 14 or 9)) m.dirty = true end
			if m.toss then turn(m, m.to, k) fly(m)
			elseif m == MW.mine then turn(m, m.to, k)
			elseif m.fall then MW.place(m)
			elseif not m.lost then
				local to = m.to
				local cf = to.cf + (m.c.air and not m.dead and m.vel or to.cf.LookVector * (m.v or 0)) * math.min(os.clock() - to.t, 0.2)
				local dy = turn(m, to, k)
				local d = (cf.Position - m.cf.Position).Magnitude
				if d > 0.01 or dy > 0.002 or (cf.LookVector - m.cf.LookVector).Magnitude > 0.002 or (cf.UpVector - m.cf.UpVector).Magnitude > 0.002 then
					m.cf = d > (m.c.air and 260 or 60) and cf or m.cf:Lerp(cf, k)
					m.dirty = true
				end
				-- дальние машины переставляем через два кадра на третий: глазу не видно, а кадр легче
				if m.dirty and (cam.FieldOfView < 40 or (turnN + m.id) % 3 == 0 or (m.cf.Position - eye).Magnitude < 1500) then m.dirty = false MW.place(m) end
			end
			MFx.step(m, dt)
			Snd.motor(m, dt, m.thrNow or 0)
		end
	end)
end
return MW
