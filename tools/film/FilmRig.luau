-- Только для съёмки роликов (в игру не входит, кладёт tools/film/rig.sh): камера по ключам, техника по маршруту, выстрелы и взрывы по часам.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Rig = { order = 99 }
local V = Vector3.new
local cam = workspace.CurrentCamera
local LP = game.Players.LocalPlayer
local function cr(a, b, c, d, x) local x2, x3 = x * x, x * x * x return (b * 2 + (c - a) * x + (a * 2 - b * 5 + c * 4 - d) * x2 + (b * 3 - a - c * 3 + d) * x3) * 0.5 end
local function lin(a, b, x) return a + (b - a) * x end
-- ключи {t, значение, значение, …}: smooth плавной кривой, иначе прямо
local function at(K, t, smooth)
	local n = #K
	if t <= K[1][1] then return K[1] end
	if t >= K[n][1] then return K[n] end
	local i = 1 while K[i + 1][1] < t do i += 1 end
	local b, c = K[i], K[i + 1]
	local a, d = K[i - 1] or b, K[i + 2] or c
	local x = (t - b[1]) / (c[1] - b[1])
	local r = { t }
	for j = 2, #b do r[j] = smooth and cr(a[j] or b[j], b[j], c[j] or b[j], d[j] or c[j] or b[j], x) or lin(b[j], c[j] or b[j], x) end
	return r
end
function Rig.start()
	if not Run:IsStudio() then return end
	local S = RS.Shared
	local C = script.Parent
	local MW, A = require(C.MachineWorld), require(C.MachineAirFx)
	local Fx, Fall = require(C.GunFx), require(C.Fall)
	local Ground, Cat, Mech = require(S.Ground), require(S.Catalog), require(S.Mech)
	local ask = RS:WaitForChild("FilmAsk")
	local P, t0, acts, port = nil, 0, {}, false
	local hide, seedN = false, 1000
	local black = Instance.new("ScreenGui") black.Name = "Вспышка0" black.IgnoreGuiInset = true black.DisplayOrder = 999 black.ResetOnSpawn = false black.Parent = LP:WaitForChild("PlayerGui")
	do local f = Instance.new("Frame") f.Size = UDim2.fromScale(1, 1) f.BackgroundColor3 = Color3.new() f.BorderSizePixel = 0 f.Parent = black end
	black.Enabled = false
	local cur, last = {}, {} -- картинки огня: в кадре набок их надо повернуть
	local function side(b: BillboardGui) -- камера повёрнута набок: сдвиг и картинка поворачиваются обратно
		local o = b.StudsOffset
		if cur[b] ~= o then local n = V(o.Y, -o.X, o.Z) cur[b] = n b.StudsOffset = n end
		for _, i in b:GetDescendants() do if i:IsA("ImageLabel") then
			if last[i] ~= i.Rotation then local n = i.Rotation + 90 last[i] = n i.Rotation = n end
		end end
	end
	local bills = {}
	local function note(x) if x:IsA("BillboardGui") then bills[x] = true end end
	for _, r in { workspace, LP:WaitForChild("PlayerGui") } do for _, x in r:GetDescendants() do note(x) end r.DescendantAdded:Connect(note) end
	local function ground(x, z, dir, up) -- стоит на земле по наклону
		local n = Ground.normal(x, z)
		local e = 5
		n = (n + Ground.normal(x + dir.X * e, z + dir.Z * e) + Ground.normal(x - dir.X * e, z - dir.Z * e)).Unit
		local f = (dir - n * dir:Dot(n)).Unit
		return CFrame.lookAt(V(x, Ground.height(x, z) + (up or 0), z), V(x, Ground.height(x, z) + (up or 0), z) + f, n)
	end
	local function pose(q, t) -- место машины на маршруте
		local c = q.m.c
		if q.path then
			local e = 0.06
			local a, b = at(q.path, t - e, true), at(q.path, t + e, true)
			local p, r = V(a[2], a[3], a[4]), V(b[2], b[3], b[4])
			local mid = at(q.path, t, true)
			local v = (r - p) / (2 * e)
			local dir = v.Magnitude > 0.5 and v.Unit or q.dir or V(0, 0, -1)
			q.dir = dir
			if c.air then
				local cf = CFrame.lookAt(V(mid[2], mid[3], mid[4]), V(mid[2], mid[3], mid[4]) + (c.kind == "heli" and (dir * V(1, 0, 1)).Magnitude > 0.05 and (dir * V(1, 0, 1)).Unit or dir))
				local far = at(q.path, t + 0.7, true)
				local turn = cf:PointToObjectSpace(V(far[2], far[3], far[4])).X / math.max(v.Magnitude * 0.7, 1)
				return cf * CFrame.Angles(math.rad(mid[6] or 0), 0, math.rad(mid[5] or 0) + (mid[5] and 0 or -math.clamp(turn * (c.kind == "heli" and 0.8 or 2.6), -1.1, 1.1))), v.Magnitude, v
			end
			local fl = V(dir.X, 0, dir.Z)
			if q.back then fl = -fl end
			return ground(mid[2], mid[4], fl.Unit, q.up), v.Magnitude * (q.back and -1 or 1), v
		end
		return q.cf, 0, Vector3.zero
	end
	local function target(q, x) -- точка мира: число значит другая машина
		if type(x) == "number" then local o = acts[x] return o.m.cf.Position + V(0, o.m.c.mid or 4, 0) end
		return x
	end
	local function aimAt(q, p, dt)
		local m = q.m
		if not m.view.turn.turret and not m.spec.parts[2] then return end
		local b = Mech.bases(m.spec, { cf = m.cf, yaw = 0, pitch = 0, myaw = 0, mpitch = 0, back = 0 })
		if not b.gun then return end
		local l = b.turret and b.turret:PointToObjectSpace(p) or m.cf:PointToObjectSpace(p)
		local yaw = math.atan2(-l.X, -l.Z)
		local g = (b.turret or m.cf) * CFrame.Angles(0, yaw, 0)
		local h = g:PointToObjectSpace(p) - g:PointToObjectSpace(b.gun.Position)
		local pitch = math.atan2(h.Y, -h.Z)
		local k = 1 - math.exp(-(q.turn or 5) * dt)
		m.yaw += (yaw - m.yaw) * k m.pitch += (pitch - m.pitch) * k
	end
	local ev = {}
	local hands -- руки с оружием убраны на время съёмки
	function ev.ask(...) ask:FireServer(...) end -- команда серверу: взрыв, бомба, дерево
	function ev.boom(p, r) Fall.boom(p, r) end
	function ev.shake(k) Fx.shake = math.max(Fx.shake or 0, k) end
	-- выстрел: машина i, орудие, снаряд, куда, сила взрыва в конце (0 нет), урон дому
	function ev.shot(i, g, s, to, r)
		local q = acts[i] local m = q.m
		to = target(q, to)
		seedN += 1
		local w = m.c.guns[g]
		local function hit(b, h) if r and r > 0 then ask:FireServer("blast", h and h.Position or b.pos, r, 60) end if q.kill and h and h.mc then for k, o in acts do if o.m.id == h.mc then ev.dead(k, "ammo", o.vel) end end end end
		if w.hang or w.sam then
			q.used = (q.used or 0) + 1
			local from = (w.hang and A.pylon(m, g) or A.tube(m, Mech.bases(m.spec, MW.pose(m)), q.used)).Position
			local dir = (to - from).Unit
			if q.up2 then dir = (dir + V(0, q.up2, 0)).Unit end
			local tg = q.tg and acts[q.tg] and acts[q.tg].m.id
			MW.shot(m, g, s, from, dir, seedN, 0, hit, w.hang and (q.vel or Vector3.zero) or Vector3.zero, tg)
			if w.hang then m.ammo[g][s] = math.max((m.ammo[g][s] or 0) - 1, 0) A.hang(m) end
			return
		end
		local mz = Mech.muzzle(m.spec, MW.pose(m))
		if w.salvo and m.c.tubes then q.used = (q.used or 0) + 1 mz = CFrame.new(A.tube(m, Mech.bases(m.spec, MW.pose(m)), q.used).Position) * mz.Rotation to = mz * V((math.random() - 0.5) * 190, (math.random() - 0.5) * 150, -3000) r = 0 end
		if w.roof then mz = Mech.roof(m.spec, MW.pose(m)) or mz end
		local d = to - mz.Position
		MW.shot(m, g, s, mz.Position, d.Unit, seedN, 0, hit)
	end
	function ev.mg(i, g, s, to, n, gap, spread, hit) -- очередь
		task.spawn(function()
			for k = 1, n do
				local p = target(acts[i], to) + V((math.random() - 0.5), (math.random() - 0.5), (math.random() - 0.5)) * (spread or 4)
				ev.shot(i, g, s, p, hit) task.wait(gap or 0.09)
			end
		end)
	end
	function ev.flare(i) local m = acts[i].m m.fl = math.max((m.fl or 40) - 2, 0) A.flare(m) end
	function ev.dead(i, how, vel) MW.E.dead(acts[i].m.id, how or "ammo", 7, vel) if vel then acts[i].free = true end end
	function ev.toss(i, to, up, t) local q = acts[i] q.free = true MW.E.toss(q.m.id, q.m.cf, to, up, t) end
	function ev.track(i, left) local m = acts[i].m MW.E.track(m.id, left, true, m.cf.Position) end
	function ev.free(i) acts[i].free = true end
	function ev.nuke(p, tsar) ask:FireServer("nuke", p, "red", tsar) end
	function ev.gun(cmd, ...) RS.GunTest:Invoke(cmd, ...) end
	local function wipe() for _, q in acts do pcall(MW.E.gone, q.m.id) end table.clear(acts) end
	local function build(list)
		wipe()
		for i, d in list or {} do
			local c = Cat.By[d.kind]
			local id = 90000 + i + math.random(1, 9) * 100
			local mods, ammo = c.air and {} or { trackL = 100, trackR = 100 }, {}
			for _, q in c.mods do mods[q.id] = q.hp end
			for k, g in c.guns do ammo[k] = table.clone(g.ammo) end
			local cf = d.path and CFrame.new(d.path[1][2], d.path[1][3], d.path[1][4]) or d.cf or ground(d.x, d.z, CFrame.Angles(0, math.rad(d.yaw or 0), 0).LookVector)
			MW.E.new({ id = id, kind = d.kind, side = d.side or "red", cf = cf, yaw = 0, pitch = 0, myaw = 0, mpitch = 0, mods = mods, marks = {}, seats = d.crew == false and {} or { LP.UserId }, ammo = ammo, fl = c.flares, atom = d.atom })
			local q = { m = MW.All[id], path = d.path, cf = cf, aim = d.aim, thr = d.thr or 1, back = d.back, turn = d.turn, up = d.up, up2 = d.up2, tg = d.tg, kill = d.kill, yaw0 = d.tyaw }
			acts[i] = q
			if c.kind == "heli" and d.path then q.m.spin = 1 end
			if q.yaw0 then q.m.yaw = math.rad(q.yaw0) end
		end
	end
	Run:BindToRenderStep("filmActs", Enum.RenderPriority.Camera.Value - 3, function(dt)
		if not P then return end
		local t = os.clock() - t0
		for _, q in acts do
			if q.free or q.m.dead then continue end
			local m = q.m
			local cf, v, vel = pose(q, math.max(t, 0))
			q.vel = vel
			m.cf, m.v, m.vel = cf, v, vel
			m.bank = 0.6
			if q.aim then local p = q.aim if type(p) == "table" then local k = at(p, t, true) p = V(k[2], k[3], k[4]) end aimAt(q, target(q, p), dt) end
			m.to = { cf = cf, yaw = m.yaw, pitch = m.pitch, myaw = m.c.air and q.thr or m.myaw, mpitch = m.mpitch, t = os.clock() }
			m.dirty = true MW.place(m)
		end
		while P.ev and P.ev[P.n] and t >= P.ev[P.n][1] do
			local e = P.ev[P.n] P.n += 1
			local ok, err = pcall(ev[e[2]], table.unpack(e, 3, 9))
			if not ok then warn("съёмка: " .. tostring(err)) end
		end
	end)
	Run:BindToRenderStep("filmCam", Enum.RenderPriority.Last.Value + 60, function(dt)
		if hide then
			for _, g in LP.PlayerGui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled and g.Name:sub(1, #"Вспышка") ~= "Вспышка" then g.Enabled = false end end
			local ch = LP.Character
			if ch and not (P and P.gun) then
				for _, x in ch:GetDescendants() do if x:IsA("BasePart") or x:IsA("Decal") then x.LocalTransparencyModifier = 1 end end
				for _, m in cam:GetChildren() do if m.Name == "В руках" then hands = m m.Parent = nil end end
			elseif hands and P and P.gun then hands.Parent = cam hands = nil end
		end
		black.Enabled = P ~= nil and P.mark == true and os.clock() < t0
		if not P then return end
		if port then for b in bills do if b.Parent then side(b) else bills[b] = nil end end end
		local roll, fov
		local t = math.max(os.clock() - t0, 0)
		if P.gun then roll, fov = 0, P.fov or 88
		else
			local k = at(P.cam, t, true)
			local p, l = V(k[2], k[3], k[4]), V(k[5], k[6], k[7])
			fov, roll = k[8] or 60, k[9] or 0
			local q = P.on and acts[P.on]
			if q then local b = P.flat and CFrame.lookAt(q.m.cf.Position, q.m.cf.Position + (q.m.cf.LookVector * V(1, 0, 1)).Unit) or q.m.cf p = b * p if P.see ~= "world" then l = b * l end end
			if P.up then p = V(p.X, math.max(p.Y, Ground.height(p.X, p.Z) + P.up), p.Z) end
			if P.see and P.see ~= "world" then l = target(nil, P.see) + V(0, P.lift or 0, 0) end
			local sh = Fx.shake or 0
			local j = (P.hand or 0.12) local w = os.clock()
			cam.CameraType = Enum.CameraType.Scriptable
			cam.CFrame = CFrame.lookAt(p, l) * CFrame.Angles(math.rad(math.noise(w * 1.3, 1) * j * 5 + math.noise(w * 17, 3) * sh * 1.6), math.rad(math.noise(w * 1.1, 7) * j * 5 + math.noise(w * 19, 5) * sh * 1.6), 0)
			if sh > 0 then Fx.shake = sh * math.exp(-4 * dt) end
		end
		cam.CFrame *= CFrame.Angles(0, 0, math.rad(roll) + (port and math.pi / 2 or 0))
		cam.FieldOfView = port and math.deg(2 * math.atan(math.tan(math.rad(math.min(fov, 118)) / 2) * 9 / 16)) or math.min(fov, 118)
	end)
	local f = Instance.new("BindableFunction") f.Name = "Film" f.Parent = RS
	f.OnInvoke = function(cmd, a, b)
		if cmd == "mode" then -- съёмка: без экранных плашек, лучшая графика, звук выключен
			hide = a ~= false port = b == true
			pcall(function() settings().Rendering.QualityLevel = Enum.QualityLevel.Level21 end)
			pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
			for _, g in game:GetService("SoundService"):GetDescendants() do if g:IsA("SoundGroup") then g.Volume = 0 end end
			for _, pl in game.Players:GetPlayers() do local h = pl.Character and pl.Character:FindFirstChildOfClass("Humanoid") if h then h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end end
			return tostring(cam.ViewportSize)
		elseif cmd == "set" then -- поставить камеру и машины в первый кадр и ждать, пока мир дорисуется
			a.n = 1 build(a.acts) t0 = os.clock() + (b or 1e9) P = a
			local l = {} for _, q in acts do table.insert(l, q.m.view.model) end
			if l[1] then pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end) end -- краска техники загружена до начала съёмки
		elseif cmd == "go" then P.mark = b == true t0 = os.clock() + (a or 0.7)
		elseif cmd == "at" then t0 = os.clock() - a -- посмотреть секунду a (для пробных снимков)
		elseif cmd == "hold" then t0 = os.clock() + 1e9
		elseif cmd == "time" then return os.clock() - t0
		elseif cmd == "gh" then return Ground.height(a, b)
		elseif cmd == "stop" then P = nil wipe()
		elseif cmd == "acts" then local r = {} for i, q in acts do r[i] = q.m.kind .. " " .. tostring(q.m.cf.Position) .. " v" .. math.floor(q.m.v) end return table.concat(r, " | ") end
		return true
	end
end
return Rig
