-- Лётчик: самолёт и вертолёт летят туда, куда смотрит мышь. Здесь камера, газ, столкновения, захват цели, пуск ракет и бомб.
-- Включает MachineDrive, когда игрок сел за ручку машины с признаком c.air. Сам полёт считает Shared.Fly.
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local Air = require(RS.Shared.Air)
local Cat = require(RS.Shared.Catalog)
local Sim = require(RS.Shared.Fly)
local Ground = require(RS.Shared.Ground)
local Fx = require(script.Parent.GunFx)
local MW = require(script.Parent.MachineWorld)
local Ray = require(script.Parent.GunRay)
local A = require(script.Parent.MachineAirFx)
local F = { mac = nil, st = nil, weapon = 0, lock = nil, mark = nil, lead = nil, warn = nil, LIMIT = 2600, TOP = 3500 } -- LIMIT: половина карты в стадах, атрибут Half у workspace её меняет
local V, rad = Vector3.new, math.rad
local cam = workspace.CurrentCamera
local Keys = require(script.Parent.UiKeys)
local Beep = require(script.Parent.MachineBeep)
local Cab = require(script.Parent.MachineCab)
task.spawn(Beep.warm)
local rot, free, eye = CFrame.identity, nil, nil -- rot: куда ведёт мышь, free: оглядеться (C)
local nextAt, down = {}, false
local ev, pos, D, ip
local seeT, markT, lastSend = 0, 0, 0

function F.init(drive, e, p, params) D, ev, pos, ip = drive, e, p, params end
local function level(v) return CFrame.lookAt(Vector3.zero, v).Rotation end
function F.begin(m)
	F.mac = m
	F.st = Sim.new(m.cf, m.v, m.cf.Y - Ground.height(m.cf.X, m.cf.Z) < 3)
	m.fly = F.st
	rot, free = level((m.cf.LookVector * V(1, 0, 1)).Unit + V(0, m.c.kind == "plane" and 0.02 or -0.06, 0)), nil
	nextAt, F.lock, F.mark, F.lead, F.warn, F.gone = {}, nil, nil, nil, nil, false
	F.weapon = 0
	for i, g in m.c.guns do if g.hang and F.weapon == 0 then F.weapon = i end end
end
function F.stop() Cab.hide() if F.mac then F.mac.fly = nil end F.mac, F.st, F.lock, F.mark, F.lead = nil, nil, nil, nil, nil end
function F.back(cf, speed) if F.st then local v = speed or F.st.v F.st = Sim.new(cf, v, not speed and F.st.ground) F.mac.fly = F.st end end
function F.look(y, p) if y then rot = CFrame.fromOrientation(p, y, 0) end local a, b = rot:ToOrientation() return b, a end
-- подвески по порядку: { номер в c.guns, оружие }
function F.list(m) local r = {} for i, g in m.c.guns do if g.hang then table.insert(r, i) end end return r end
function F.pick(n) local l = F.list(F.mac) if l[n] and l[n] ~= F.weapon then F.weapon = l[n] F.lock = nil F.mark = nil return true end return false end

local function live(m, id) return m.mods[id] == nil or m.mods[id] > 0 end
local function height(x, z) return Ground.height(x, z) + 0.14 end
-- во что врезались: нос с хвостом и крылья (винт) против домов и стен базы
local function bump(m, a, b)
	local c, move = m.c, b.Position - a.Position
	local mid = b.Position + b.UpVector * c.mid
	local tail = mid - b.LookVector * c.len * 0.3
	local r = Ray.hit(tail - move, b.LookVector * c.len * 0.76 + move, false, true)
	if r then return r end
	local w = c.kind == "heli" and 12 or c.wing * 0.46
	local up = c.kind == "heli" and b.UpVector * 8 or Vector3.zero
	return Ray.hit(mid + up - b.RightVector * w, b.RightVector * w * 2, false, true) or c.kind == "heli" and Ray.hit(mid + up - b.LookVector * w, b.LookVector * w * 2, false, true) or nil
end

-- ---------- захват ----------
local function seek(m, sh, look, dt)
	F.cone = nil
	if not sh or sh.bomb or not (sh.seek == "ir" or sh.seek == "rad") or (m.ammo[F.weapon][1] or 0) <= 0 then F.lock = nil return end
	local from = m.cf.Position + V(0, m.c.mid, 0)
	local cone = sh.seek == "ir" and 0.982 or 0.965
	F.cone = (not F.st.ground or m.c.kind == "heli") and cone or nil -- круг головки на экране
	local old = F.lock
	local best, bs, bd = nil, 0, 0
	for _, q in MW.All do
		if q.side == m.side or q.dead or q == m then continue end
		local d = q.cf.Position + V(0, q.c.mid or 4, 0) - from
		local L = d.Magnitude
		if L > sh.reach * (q.c.stealth or 1) or L < 50 then continue end
		local k = d.Unit:Dot(look)
		if k < (old and old.m == q and cone - 0.02 or cone) then continue end
		local s = k + (old and old.m == q and 0.02 or 0) + (q.c.air and 0.004 or 0)
		if s > bs then best, bs, bd = q, s, L end
	end
	if not best then F.lock = nil return end
	if not old or old.m ~= best then old = { m = best, t = 0, T = sh.seek == "ir" and 0.7 or 1.1, sees = true } F.lock = old end
	old.d = bd
	seeT -= dt
	if seeT <= 0 then
		seeT = 0.2
		local p = best.cf.Position + V(0, best.c.mid or 4, 0)
		old.sees = Ray.hit(from, p - from, true) == nil
	end
	old.t = old.sees and old.t + dt or math.max(old.t - dt * 2, 0)
	old.on = old.t >= old.T
end
-- куда упадёт бомба или прилетит снаряд блока, если пустить сейчас
local function impact(m, w)
	local sh = w.shells[1]
	local p = m.cf.Position + V(0, m.c.mid - 2, 0)
	local v = F.vel()
	if sh.rocket then
		local d = (v * 0.6 + m.cf.LookVector * sh.v * Cat.M)
		local r = Ray.hit(p, d * 5, true)
		return r and r.Position or nil
	end
	if sh.nuke then v -= V(0, 6, 0) else v -= V(0, 4, 0) end
	local s = 0.2
	for _ = 1, 160 do
		if sh.nuke then v = Air.chute(v, s) else v -= V(0, Air.DROP * s, 0) end
		local d = v * s
		local r = Ray.hit(p, d, true, true)
		if r then return r.Position end
		p += d
		local g = Ground.height(p.X, p.Z)
		if p.Y <= g + (sh.nuke and Air.LOW or 0) then return V(p.X, g, p.Z) end
	end
	return nil
end
function F.vel()
	local s = F.st
	return F.mac.c.kind == "heli" and s.vel or Sim.dir(s) * s.v
end

-- ---------- пуск ----------
function F.launch(m)
	local g = F.weapon
	local w = m.c.guns[g]
	if not w or F.st.ground and m.c.kind == "plane" or workspace:GetAttribute("Hold") then return end
	local sh, t = w.shells[1], os.clock()
	if (m.ammo[g][1] or 0) <= 0 or t < (nextAt[g] or 0) then return end
	local tg = nil
	if not sh.bomb and (sh.seek == "ir" or sh.seek == "rad") then
		if not (F.lock and F.lock.on) then F.note("Нет захвата") nextAt[g] = t + 0.35 return end
		tg = F.lock.m.id
	end
	nextAt[g] = t + w.reload
	local cf = A.pylon(m, g)
	m.ammo[g][1] -= 1
	local dir = m.cf.LookVector
	if sh.rocket then dir = (m.cf.Rotation * CFrame.Angles((math.random() - 0.5) * 0.014, (math.random() - 0.5) * 0.014, 0)).LookVector end
	local seed = math.random(1, 1e6)
	local n = D.seq()
	local vel = F.vel()
	ev:FireServer("shot", g, 1, n, cf.Position, dir, seed, vel, tg)
	local b = MW.shot(m, g, 1, cf.Position, dir, seed, n, D.land, vel, tg)
	if b and sh.seek == "beam" then b.aim = function() if F.mac ~= m then return nil end return F.aim, cam.CFrame.Position end end
	A.hang(m)
	if sh.nuke then F.note("Бомба пошла, уходи") Fx.shake = math.max(Fx.shake or 0, 0.7) end
	D.fresh()
end
-- волна ядерной догнала в воздухе: бросает в сторону и кренит
function F.gust(push, roll)
	local s = F.st
	if not F.mac or not s then return end
	F.gale = { t = os.clock(), push = push, roll = roll }
	Fx.shake = math.max(Fx.shake or 0, 3)
end
function F.note(s) F.say = { s = s, t = os.clock() } end
-- куда смотрит пушка самолёта: нос, но в пару градусов доворачивает к точке прицела
function F.gunDir(m)
	local n = m.cf.LookVector
	local to = rot.LookVector
	local a = math.acos(math.clamp(n:Dot(to), -1, 1))
	return a < 0.045 and to or n:Lerp(to, 0.045 / a).Unit
end

-- ---------- кадр ----------
function F.step(m, dt)
	local s, c = F.st, m.c
	local plane = c.kind == "plane"
	local G = plane and "p_" or "h_" -- раздел клавиш
	local w = m.c.guns[F.weapon]
	local sh = w and w.shells[1]
	UIS.MouseBehavior = Keys.open and Enum.MouseBehavior.Default or Enum.MouseBehavior.LockCenter
	local bombs = D.sight and sh and sh.bomb and not s.ground
	local cab = Cab.on and Cab.has(m) and not D.free and not (D.sight and (not plane or bombs and F.mark ~= nil)) -- смотрим из кабины
	local fov = D.sight and (bombs and 50 or D.zoom() == 1 and 34 or D.zoom() == 2 and 18 or 10) or 70 + math.clamp(s.v / (c.vmax / Sim.KMH), 0, 1) * 6
	-- мышь
	local dm = UIS:GetMouseDelta()
	local sens = rad(plane and 0.17 or 0.24) * fov / 70 * Keys.sens(G)
	dm = V(dm.X, dm.Y * Keys.flip(G), 0) + V(Keys.axis(G .. "lr", G .. "ll"), Keys.axis(G .. "ld", G .. "lu"), 0) * rad(62) * dt / sens -- мышь и стрелки
	if Keys.on(G .. "look") then
		free = free or { 0, 0 }
		free[1] -= dm.X * sens * 1.6 free[2] = math.clamp(free[2] - dm.Y * sens * 1.6, -1.4, 1.4)
	else
		if free then free = nil end
		if plane then
			rot = rot * CFrame.Angles(-dm.Y * sens, -dm.X * sens, 0)
			local l = rot.LookVector
			if math.abs(l.Y) < 0.95 then rot = rot:Lerp(level(l), math.min(dt * 3.2 * (1 - math.abs(l.Y)), 1)) end
			rot = rot:Orthonormalize()
		else
			local p, y = rot:ToOrientation()
			rot = CFrame.fromOrientation(math.clamp(p - dm.Y * sens, -1.2, 0.7), y - dm.X * sens, 0)
		end
	end
	local want = rot.LookVector
	local soft = nil -- куда мягко отвести взгляд у потолка
	-- край карты: предупреждение за 3 секунды, за краем сервер даёт 10 секунд (MachineEdge). Потолок: машина сама опускает нос
	local p0 = s.cf.Position
	F.warn = nil
	local half = workspace:GetAttribute("Half") or F.LIMIT
	local soon = p0 + s.cf.LookVector * s.v * 3 -- где машина будет через 3 секунды
	if math.max(math.abs(soon.X), math.abs(soon.Z)) > half then F.warn = "Край карты" end
	if p0.Y > F.TOP then F.warn = "Потолок" local f = want * V(1, 0, 1) if f.Magnitude < 0.3 then f = s.cf.LookVector * V(1, 0, 1) end if f.Magnitude < 0.05 then f = V(0, 0, 1) end want = (f.Unit + V(0, -0.25, 0)).Unit if rot.LookVector.Y > -0.1 then soft = want end end
	if soft then rot = rot:Lerp(level(soft), math.min(dt * 1.6, 1)) end
	-- рычаги
	local engine = m.mods.engine and (live(m, "engine") and 1 or 0) or (live(m, "engineL") and 0.5 or 0) + (live(m, "engineR") and 0.5 or 0)
	if m.dead then engine = 0 end
	local thr = Keys.axis(G .. "fwd", G .. "back")
	local up = plane and 0 or Keys.axis("h_up", "h_down")
	if not plane and p0.Y > F.TOP * 0.4 then up = math.min(up, 0) end
	if workspace:GetAttribute("Phase") == "count" then thr, up = 0, 0 end -- до начала боя моторы молчат
	local input = { want = want, thr = thr, roll = Keys.axis(G .. "left", G .. "right"), up = up, brake = plane and Keys.on("p_brake"), engine = engine, wl = live(m, plane and "wingL" or "rotor"), wr = live(m, plane and "wingR" or "trotor"), tail = live(m, "tail"), height = height }
	if not F.gone then
		local n = math.max(1, math.ceil(dt * 45))
		for _ = 1, n do
			local was = s.cf
			local res = (plane and Sim.plane or Sim.heli)(s, c, input, dt / n)
			local hit = res ~= "crash" and bump(m, was, s.cf)
			local fast = plane and s.v or s.vel.Magnitude
			if hit then
				if fast > (plane and 16 or 14) then res = "crash" else s.cf = was s.v = 0 s.vel = Vector3.zero if not plane and not s.ground then s.vel = hit.Normal * 6 s.cf += hit.Normal * 0.4 end end
			end
			if res == "land" then Fx.shake = math.max(Fx.shake or 0, 0.5) end
			if res == "crash" then F.gone = true ev:FireServer("crash", s.cf) break end
		end
		local g = F.gale
		if g then
			local k = 1 - (os.clock() - g.t) / 1.6
			if k <= 0 or s.ground then F.gale = nil else s.cf = (s.cf * CFrame.Angles(0, 0, g.roll * k * dt * 2)) + g.push * k * dt end
		end
		m.cf, m.v = s.cf, plane and s.v or s.v
		m.vel = F.vel()
	end
	if Keys.on(G .. "fix") and s.ground and thr == 0 and math.abs(s.v) < 1 and os.clock() > (F.fixT or 0) then F.fixT = os.clock() + 1 ev:FireServer("fix") end
	-- камера
	local see = free and rot * CFrame.fromOrientation(free[2], free[1], 0) or rot
	local from
	if bombs and F.mark then -- бомбовый прицел: смотрим вниз на место падения
		from = m.cf.Position + V(0, c.mid - (c.big and 9 or 5), 0)
		local to = F.mark - from
		local l = CFrame.lookAt(from, F.mark, (m.cf.LookVector * V(1, 0, 1)).Unit + V(0, 0.05, 0))
		if to.Magnitude > 5 then see = l.Rotation end
	elseif D.sight and not plane then from = D.mount(m, m.yaw).Position + V(0, -1.2, 0) - m.cf.LookVector * 1
	elseif cab then
		from, see = Cab.view(m, rot.LookVector, free, dt)
	else
		local back = D.away(c, dt)
		local focus = m.cf.Position + V(0, c.mid, 0) + see.UpVector * back * 0.175
		from = focus - see.LookVector * back
		local g = Ground.height(from.X, from.Z) + 2
		if from.Y < g then from = V(from.X, g, from.Z) end
		local r = Ray.hit(focus, from - focus, true, true)
		if r then from = r.Position + r.Normal * 0.6 end
	end
	if not cab then Cab.hide() end
	local inside = D.sight and (bombs and F.mark ~= nil or not plane)
	if (m.view.model.Parent ~= nil) == inside then m.view.model.Parent = not inside and MW.home or nil end
	local shake = (Fx.shake or 0) + (plane and s.g > 4 and (s.g - 4) * 0.05 or 0)
	if D.free then cam.CFrame = D.free else cam.CFrame = CFrame.new(from) * see.Rotation * CFrame.Angles((math.random() - 0.5) * shake * 0.014, (math.random() - 0.5) * shake * 0.014, 0) end
	cam.FieldOfView += (fov - cam.FieldOfView) * math.min(dt * 9, 1)
	-- точка прицела
	local look = cab and rot.LookVector or see.LookVector
	F.way = cab and from + look * 1000 or nil -- где на экране точка мыши, если камера смотрит не туда
	local start = from + look * ((inside or cab) and 2 or (D.awayNow or c.cam) * 0.8)
	local r = Ray.any(start, look * 5200, D.rpl or {})
	local aim = r and r.Position or start + look * 5200
	local om, oh = MW.ray(start, aim, m.id)
	if oh then aim = oh.pos end
	F.aim, D.aim, D.over = aim, aim, om
	F.sky = not r and not oh
	-- пушка
	D.gun, D.off = nil, 0
	if plane then
		local mz = m.cf * CFrame.new(m.spec.muzzle * m.spec.cell)
		if (m.c.guns[1].ammo[1] or 0) > 0 then D.gun = mz.Position + F.gunDir(m) * 1500 end
		F.nose = mz.Position + m.cf.LookVector * 1500
	else F.nose = nil if D.hold == "main" then D.swing(m, aim, dt) end end
	if D.trigger and D.hold == "main" and not (plane and s.ground and s.v < 1 and false) then D.fire(1) end
	-- упреждение для пушки по воздушной цели
	F.lead = nil
	if plane and D.gun then
		local best, bd = nil, 2200
		for _, q in MW.All do
			if q.c.air and q.side ~= m.side and not q.dead and q.cf.Y - Ground.height(q.cf.X, q.cf.Z) > 12 then
				local d = q.cf.Position - m.cf.Position
				if d.Magnitude < bd and d.Unit:Dot(m.cf.LookVector) > 0.86 then best, bd = q, d.Magnitude end
			end
		end
		if best then F.lead = best.cf.Position + V(0, best.c.mid, 0) + (best.vel or best.cf.LookVector * (best.v or 0)) * (bd / (900 * Cat.M)) end
	end
	-- подвеска
	seek(m, sh, look, dt)
	markT -= dt
	if markT <= 0 then markT = 1 / 20 F.mark = w and (sh.bomb or sh.rocket) and (m.ammo[F.weapon][1] or 0) > 0 and (not s.ground or not plane) and impact(m, w) or nil end
	local space = Keys.on(G .. "second")
	if space and w and (not down or sh.rocket or sh.bomb and not sh.nuke) then F.launch(m) end
	down = space
	if plane and Keys.on("p_cobra") and not F.zDown then
		local no = Sim.canCobra(s, c)
		if not no then Sim.cobra(s) Fx.shake = math.max(Fx.shake or 0, 0.8) A.vapor(m) elseif no == "slow" then F.note("Мало скорости") elseif no == "fast" then F.note("Слишком быстро, сбрось газ") end
	end
	F.zDown = plane and Keys.on("p_cobra")
	if Keys.on(G .. "flare") and os.clock() > (F.flT or 0) then F.flT = os.clock() + 0.95 if (m.fl or 0) > 0 then ev:FireServer("flare") end end
	F.threat = A.threat(m.id, m.cf.Position)
	Beep.tick(F.threat)
	MW.place(m)
	local t = os.clock()
	if t - lastSend > 1 / 15 and not F.gone then lastSend = t pos:FireServer(m.cf, m.yaw, m.pitch, m.v, s.thr) end
end
return F
