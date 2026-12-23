-- Игрок за рулём: сесть и выйти, езда, башня за взглядом, прицел, выстрелы, ремонт.
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Cat = require(RS.Shared.Catalog)
local Mech = require(RS.Shared.Mech)
local Drive = require(RS.Shared.Drive)
local Ground = require(RS.Shared.Ground)
local MW = require(script.Parent.MachineWorld)
local Fx = require(script.Parent.GunFx)
local Snd = require(script.Parent.GunSound)
local Ray = require(script.Parent.GunRay)
local Gun = require(script.Parent.Gun)
local Air = require(RS.Shared.Air)
local Keys = require(script.Parent.UiKeys)
local Fly = require(script.Parent.MachineFly)
local Cab = require(script.Parent.MachineCab)
local Heat = require(script.Parent.MachineHeat)
local Aim = require(script.Parent.MachineAim)
local D = { order = 56, back = 1, mac = nil, shell = 1, sight = false, near = nil, aim = nil, ready = 1, result = nil }
local V, V2 = Vector3.new, Vector2.new
local AFx = require(script.Parent.MachineAirFx)
local cam = workspace.CurrentCamera
local ev, pos
local yaw, pitch, zoom = 0, -0.12, 1
local st, seqN = nil, 0
local nextMain, nextMg, lastSend, ramT = 0, 0, 0, 0
local changed = Instance.new("BindableEvent") D.Changed = changed.Event
local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude
local ip = RaycastParams.new() ip.FilterType = Enum.RaycastFilterType.Include

-- во что упирается машина: дома, обломки, деревья и камни по данным мира (GunRay)
local W = {}
function W.height(x, z, y)
	local g = Ground.height(x, z)
	local top = Ray.top(x, z, y + 2.7, y + 3.2 - g)
	return top and top > g and top or g
end
-- упёрлись в дом, забор или дерево: просим сервер сломать, а сами теряем ход. Камень не сдвинуть, тонкой машине толстый ствол тоже
function W.block(cf, v)
	local m = D.mac
	local b = m.spec.parts[1].b
	local s = m.spec.cell
	local f = v > 0 and -1 or 1
	local size = V(b.nx * 0.86, 9, 6) * s
	local at = cf * CFrame.new(0, 3.1 + 4.5 * s, f * (b.nz * 0.4 * s + 0.6))
	local t = os.clock()
	local heavy = m.c.mass > 30
	local fast = math.abs(v) * (heavy and 1 or m.c.mass > 10 and 0.8 or 0.55) > 5
	local n = Ray.box(at, size)
	if not n then
		local q = Ray.trunk(at, size)
		if not q then return 1 end
		if not q.wood or q.wide > Drive.trunk(m.c) then if math.abs(v) > 8 then Fx.shake = math.max(Fx.shake or 0, math.min(math.abs(v) / 30, 0.8)) end return 0 end
		if t > ramT then ramT = t + 0.12 ev:FireServer("ram", q.at + V(0, 3, 0), v, true) Fx.shake = math.max(Fx.shake or 0, 0.25) end
		return heavy and 0.96 or 0.7
	end
	if fast then
		if t > ramT then
			ramT = t + 0.1
			ev:FireServer("ram", n, v)
			Fx.shake = math.max(Fx.shake or 0, math.min(math.abs(v) / 40, 0.9))
			return heavy and 0.8 or 0.35
		end
		return heavy and 0.97 or 0.8
	end
	return 0
end

local tossed = false
-- что держит моё место: "main" башня и пушка, "mg" пулемёт на крыше, nil десант
local function holds(m, seat)
	if seat == 1 then return not (m.c.second == "main" and (m.seats[2] or 0) ~= 0) and "main" or nil end
	return seat == 2 and m.c.second ~= "" and m.c.second or nil
end
-- ось пушки: башня или, у вертолёта, место ствола в корпусе
local function mount(m, yaw)
	if m.c.air then return m.cf * CFrame.new(m.spec.muzzle * m.spec.cell) * CFrame.Angles(0, yaw, 0) end
	return nil
end
local function role(m, seat)
	D.seat, D.hold = seat, holds(m, seat)
	MW.own, MW.hold = m, D.hold
	MW.mine = seat == 1 and m or nil
	MW.ownGun = D.hold == "main" and { true, not m.c.air } or D.hold == "mg" and { [3] = true } or {}
	if seat == 1 and m.c.air then -- лётчик: подвески его, пушка вертолёта у стрелка, если он сел
		for i, g in m.c.guns do if g.hang then MW.ownGun[i] = true end end
		if Fly.mac ~= m then Fly.begin(m) end
		return
	end
	if Fly.mac then Fly.stop() end
	if seat == 1 then if not st then st = Drive.new(m.cf) end else st = nil m.to.cf = m.cf m.to.t = os.clock() end
end
local function sit(m, seat)
	if D.mac ~= m then
		D.mac = m
		local _, y = m.cf:ToOrientation()
		yaw, pitch, D.shell = y + m.yaw, -0.12, 1
		D.awayNow = nil
		Aim.reset()
		local k = m.keep or {} -- перезарядку машина помнит: вышел и сел снова, быстрее она не стала
		nextMain, nextMg, D.reload, D.rack = math.max(k[1] or 0, os.clock() + 1), math.max(k[2] or 0, os.clock() + 1), k[3], k[4]
		Gun.setOff(true)
		cam.CameraType = Enum.CameraType.Scriptable
		D.rpl = { Fx.home, cam, MW.home, me.Character }
	end
	D.sight = false D.trigger = false
	role(m, seat)
	changed:Fire()
end
local function stand()
	if not D.mac then return end
	local m = D.mac
	m.keep = { nextMain, nextMg, D.reload, D.rack }
	m.view.model.Parent = MW.home
	Fly.stop() Cab.hide()
	m.to = { cf = m.cf, yaw = m.yaw, pitch = m.pitch, myaw = m.myaw, mpitch = m.mpitch, t = os.clock() } m.v = 0
	D.mac, D.seat, D.hold, MW.mine, MW.own, MW.hold, MW.ownGun, st = nil, nil, nil, nil, nil, nil, {}, nil
	cam.CameraType = Enum.CameraType.Custom cam.FieldOfView = 70
	UIS.MouseBehavior = Enum.MouseBehavior.Default UIS.MouseDeltaSensitivity = 1
	Gun.setOff(false)
	changed:Fire()
end

-- всё, что нужно лётчику (MachineFly)
D.mount = mount D.rp = rp
function D.zoom() return zoom end
function D.seq() seqN += 1 return seqN end
function D.fresh() changed:Fire() end
function D.land(b, r, man)
	if not r then ev:FireServer("hit", b.seq, b.pos) return end
	if type(r) == "table" and r.mc then ev:FireServer("hit", b.seq, r.Position, r.mc, r.part, r.cell) return end
	ev:FireServer("hit", b.seq, man and r.Position or r.Position - r.Normal * 0.3, nil, nil, nil, man, man and r.Instance.Name)
end
-- как далеко камера сейчас: плавно едет за колёсиком
function D.away(c, dt) local want = c.cam * D.back D.awayNow = (D.awayNow or want) + (want - (D.awayNow or want)) * math.min(dt * 10, 1) return D.awayNow end
local function muzzle(m, roof) local p = MW.pose(m) return roof and Mech.roof(m.spec, p) or Mech.muzzle(m.spec, p) end
-- вторая пушка заряжает то же, что выбрано в первой: фугас к фугасу
function D.second(m) local w = m.c.guns[2] return w and w.shells[D.shell or 1] and D.shell or 1 end
function D.fire(g)
	local m = D.mac
	if not m or m.dead or workspace:GetAttribute("Hold") then return end
	local w = m.c.guns[g]
	if not w or not MW.ownGun[g] then return end
	local s = g == 1 and D.shell or g == 2 and D.second(m) or 1
	local t = os.clock()
	if t < (g == 1 and nextMain or nextMg) then return end
	if (m.ammo[g][s] or 0) <= 0 then return end
	if not w.roof and (m.mods.breech and m.mods.breech <= 0 and g == 1 or (m.mods.gunner or 1) <= 0 and (m.mods.commander or 0) <= 0) then return end
	local step = w.mg and 60 / w.rpm or w.reload * ((m.mods.loader or 1) <= 0 and 1.6 or 1)
	local tg = nil
	if w.sam then -- ракета ПВО без захвата не уходит
		tg = Aim.ready(g)
		if not tg then if t > (D.sayT or 0) then D.sayT = t + 0.8 Fly.note(w.dome and "Нет снаряда в прицеле" or "Нет захвата") end return end
	end
	if w.groza and (not Aim.at or Aim.banned(D.mac, Aim.at)) then
		if t > (D.sayT or 0) then D.sayT = t + 0.8 Fly.note(Aim.at and "Близко к базе" or "Наводи с карты") end
		return
	end
	if g == 1 and not w.mg and Aim.lobbed(m) and (D.off or 0) > 0.03 then -- навес с недоведённым стволом упал бы рядом
		if t > (D.sayT or 0) then D.sayT = t + 0.8 Fly.note(m.c.arc and (D.past or 0) > 0.03 and "Поверни машину к цели" or "Ствол ещё наводится") end
		return
	end
	if w.salvo then -- залп: сходят одна за другой, потом долгая перезарядка
		D.rack = D.rack or w.salvo
		if D.rack > 1 then step = w.gap D.rack -= 1 else D.rack = w.salvo end
	end
	if g == 1 and not w.mg and not w.hang and not w.sam and step > 1.5 then Snd.here("load", 170, 1, math.max(step - 1.5, 0.3)) end
	if g == 1 then nextMain = t + step if step > 1 or not w.salvo then D.reload = { t = t, T = step } end else nextMg = t + step end
	m.ammo[g][s] -= 1
	seqN += 1
	local seed = math.random(1, 1e6)
	local cf = muzzle(m, w.roof)
	if w.twin then cf = cf * CFrame.new((seed % 2 * 2 - 1) * w.twin * 0.357, 0, 0) end
	if (w.sam or w.tubes or w.salvo) and m.c.tubes then
		local p = MW.pose(m)
		cf = AFx.tube(m, Mech.bases(m.spec, p), w.salvo and w.salvo - (D.rack or w.salvo) or w.ammo[1] - m.ammo[g][1])
		if w.salvo then cf = CFrame.new(cf.Position) * muzzle(m).Rotation end
	end
	local from, dir = cf.Position, cf.LookVector
	if w.sam and w.shells[s].vls then dir = V(0, 1, 0) end
	if m.c.kind == "plane" then dir = Fly.gunDir(m) end
	if m.c.kind == "plane" and w.mg then dir = (CFrame.lookAt(Vector3.zero, dir) * CFrame.Angles((math.random() - 0.5) * 0.005, (math.random() - 0.5) * 0.005, 0)).LookVector
	elseif w.mg then local a, k = math.random() * 6.28, math.random() * 0.0035 dir = (cf * CFrame.Angles(math.sin(a) * k, math.cos(a) * k, 0)).LookVector end
	local far = g <= 2 and not w.mg and not w.hang and w.shells[s].kind ~= "atgm" and D.far or nil
	if far and g == 2 then -- вторая пушка Мауса: своя поправка на дальность, ствол общий с первой
		if D.aim then
			local sh = w.shells[s]
			local L = math.clamp(far, 20, (sh.max or 2000) * Cat.M)
			local need = D.aim - from
			need = (need + V(0, need.Magnitude * Cat.arc(sh, L) / L, 0)).Unit
			if need:Dot(dir) > 0.985 then dir = need end
		end
	elseif far and Aim.lobbed(m) then -- навес: куда-то внутри круга
		local sh = w.shells[s]
		if D.aim then -- ствол почти дошёл: берём точный угол, на крутой дуге и градус уводит далеко
			local L = math.clamp(far, 20, (sh.max or 2000) * Cat.M)
			local need = D.aim - from
			need = (need + V(0, need.Magnitude * Cat.arc(sh, -L) / L, 0)).Unit
			if need:Dot(dir) > 0.9975 then dir = need end
		end
		local side, more = Aim.spread(sh, far)
		dir = CFrame.Angles(0, side, 0) * dir
		far = -math.clamp(far + more, 20, (w.shells[s].max or 2000) * Cat.M)
		Aim.bloom = 1
	end
	ev:FireServer("shot", g, s, seqN, from, dir, seed, nil, tg, far)
	local b = MW.shot(m, g, s, from, dir, seed, seqN, D.land, nil, tg, far)
	-- ракета по проводу идёт туда, куда смотрит прицел
	if b.sh.kind == "atgm" and not w.sam then b.guide = function(q, dt)
		local aim = D.mac == m and D.aim or nil
		if not aim or q.t < 0.12 then return nil end
		local line = (aim - cam.CFrame.Position).Unit
		local ahead = cam.CFrame.Position + line * ((q.pos - cam.CFrame.Position):Dot(line) + 26)
		local want = (ahead - q.pos).Unit
		return q.vel:Lerp(want * q.vel.Magnitude, math.min(dt * 7, 1)).Unit * q.vel.Magnitude
	end end
	if st then Drive.kick(st, m.yaw, (w.kick or 0) * 1.5 * (m.c.mass > 30 and 1 or 1.2)) end
	if w.roof or w.big then Fx.shake = math.max(Fx.shake or 0, m.c.air and 0.5 or 0.35) end
	if st and not w.mg and not w.sam and not w.salvo then st.v -= math.cos(m.yaw) * 1.6 end
	changed:Fire()
end

-- сменить снаряд: заново зарядить быстрее, чем с нуля
function D.pick(n)
	if D.mac and D.mac.c.air then if D.seat == 1 and Fly.pick(n) then changed:Fire() end return end
	local w = D.mac and D.hold == "main" and D.mac.c.guns[1]
	if not w then return end
	if w.shells[n] and D.shell ~= n then D.shell = n if not w.mg then nextMain = math.max(nextMain, os.clock() + w.reload * 0.6) D.reload = { t = os.clock(), T = w.reload * 0.6 } end changed:Fire() end
end

-- куда на самом деле прилетит: первая преграда на пути снаряда. Там стоят метка пушки и кольцо перезарядки
local function gunAt(m, roof)
	if Aim.at and not roof then return Aim.at end -- вид сверху: место удара показывает круг
	local mz = muzzle(m, roof)
	local w = m.c.guns[1]
	local sh = not roof and w.shells[D.shell or 1] or w.shells[1]
	local p = mz.Position
	local function seg(to)
		local r = Ray.any(p, to - p, D.rpl or {})
		local e = r and r.Position or to
		local om, h = MW.ray(p, e, m.id)
		if not roof then D.meet = h and { m = om, h = h, dir = (e - p).Unit, dist = (h.pos - mz.Position).Magnitude, sh = sh } or nil end -- кого и куда достанет снаряд: прицел красится по пробитию
		return h and h.pos or r and e
	end
	if roof or w.mg or w.hang or sh.kind == "atgm" then local to = p + mz.LookVector * 7600 return seg(to) or to end
	local lob = D.far and Aim.lobbed(m)
	if lob then if D.gunWas and os.clock() < (D.gunT or 0) then return D.gunWas end D.gunT = os.clock() + 0.1 end -- длинная дуга: десять раз в секунду хватает
	local v, g, T = Cat.launch(sh, mz.LookVector, lob and -D.far or D.far)
	local n = lob and 14 or D.far and D.far > Cat.LOB * Cat.M and 10 or 3 -- прямой выстрел почти прямой, дуга точнее
	local dt = T * 1.3 / n
	for _ = 1, n do
		local to = p + v * dt - V(0, g * dt * dt / 2, 0)
		local h = seg(to)
		if h then D.gunWas = h return h end
		p, v = to, v - V(0, g * dt, 0)
	end
	return p
end
-- пушка догоняет точку прицела
function D.swing(m, aim, dt)
	local c = m.c
	-- поправка на дальность: ствол поднимается сам, дальше 1 км навесом
	local w = c.guns[1]
	local sh = w.shells[D.shell or 1] or w.shells[1]
	if D.far and not w.mg and not w.hang and sh.kind ~= "atgm" then
		local L = math.clamp(D.far, 20, (sh.max or 2000) * Cat.M)
		aim += V(0, (aim - muzzle(m).Position).Magnitude * Cat.arc(sh, Aim.lobbed(m) and -L or L) / L, 0)
	end
	if c.body then -- танк без башни: по горизонту поворачивает корпус, по вертикали наклоняет его подвеска, немного ходит и сам ствол
		local l = (Drive.cf(st or Drive.new(m.cf)) * CFrame.new(Mech.bases(m.spec, { cf = CFrame.identity, yaw = 0, pitch = 0 }).gun.Position)):PointToObjectSpace(aim)
		local dy = math.atan2(-l.X, -l.Z)
		local moving = Keys.axis("t_left", "t_right") ~= 0
		local alive = st and m.mods.engine > 0 and m.mods.driver > 0 and m.mods.trackL > 0 and m.mods.trackR > 0
		if alive and not moving and not st.air then
			local k = math.rad(c.tur) * dt
			st.yaw += math.clamp(dy * math.min(dt * 9, 1), -k, k)
		end
		local p = math.clamp(math.atan2(l.Y, math.sqrt(l.X * l.X + l.Z * l.Z)), math.rad(c.lo), math.rad(c.hi))
		local was = (m.tilt or 0) + m.pitch
		local k = math.rad(c.elev) * dt
		local now = was + math.clamp(p - was, -k, k)
		m.tilt, m.pitch, m.yaw = now * 0.6, now * 0.4, 0
		if st and not m.toss then m.cf = Drive.cf(st) * CFrame.Angles(m.tilt, 0, 0) end
		D.gun = gunAt(m)
		D.off = math.abs(dy)
		return
	end
	local tl = (mount(m, 0) or Mech.bases(m.spec, { cf = m.cf, yaw = 0, pitch = 0 }).turret):PointToObjectSpace(aim)
	local wy = math.atan2(-tl.X, -tl.Z)
	local slow = (m.mods.gunner or 1) <= 0 and 0.4 or 1
	local want = c.arc and Cat.yaw(c, wy) or wy
	if c.arc then
		-- цель сзади: башня не мечется от упора к упору, пока цель не подойдёт к другому борту
		if want * m.yaw < 0 and math.abs(m.yaw) > math.rad(c.arc) - 0.05 and math.abs(wy) > math.rad(c.arc + 45) then want = m.yaw end
		D.stop, D.past = m.yaw < 0 and -1 or 1, math.abs(wy) - math.rad(c.arc) -- на каком упоре и насколько взгляд дальше него
	end
	local dy = c.arc and want - m.yaw or (wy - m.yaw + math.pi) % (2 * math.pi) - math.pi
	m.yaw += math.clamp(dy, -math.rad(c.tur) * dt * slow, math.rad(c.tur) * dt * slow)
	local gl = (mount(m, m.yaw) or Mech.bases(m.spec, { cf = m.cf, yaw = m.yaw, pitch = 0 }).gun):PointToObjectSpace(aim)
	local wp = math.clamp(math.atan2(gl.Y, math.sqrt(gl.X * gl.X + gl.Z * gl.Z)), math.rad(c.lo), math.rad(c.hi))
	m.pitch += math.clamp(wp - m.pitch, -math.rad(c.elev) * dt * slow, math.rad(c.elev) * dt * slow)
	D.gun = gunAt(m)
	D.off = math.abs((wy - m.yaw + math.pi) % (2 * math.pi) - math.pi)
	if Aim.lobbed(m) then D.off = math.max(D.off, math.abs(math.atan2(gl.Y, math.sqrt(gl.X * gl.X + gl.Z * gl.Z)) - m.pitch)) end -- навес: ствол ещё поднимается
end
-- сервер помнит, сколько ещё заряжать: сел в чужую или пересел в новую, полоса перезарядки правдивая
local function sync(m, rack, rest)
	local t, w = os.clock(), m.c.guns[1]
	local mine = D.mac == m
	local k = mine and { nextMain, nextMg, D.reload, D.rack } or m.keep or { 0, 0 }
	local a, b = rest[1] or 0, rest[m.c.guns[2] and m.c.guns[2].roof and 3 or D.hold == "mg" and 3 or 2] or 0
	if a > 0.05 and math.abs(t + a - k[1]) > 0.25 then
		k[1] = t + a
		local T = math.max(w.reload or 0, a)
		if not w.mg and T > 0.5 then k[3] = { t = t - (T - a), T = T } end
	end
	if b > 0.05 then k[2] = t + b end
	k[4] = rack ~= nil and rack > 0 and rack or nil
	if mine then nextMain, nextMg, D.reload, D.rack = k[1], k[2], k[3], k[4] else m.keep = k end
end
function D.start()
	ev, pos = RS:WaitForChild("Machine"), RS:WaitForChild("MachinePos")
	Fly.init(D, ev, pos, ip)
	Aim.init(D)
	MW.onEvent = function(kind, a, b, c, d)
		if kind == "ammo" then local m = MW.All[a] if m then m.ammo = b if d then sync(m, c, d) end changed:Fire() end
		elseif kind == "result" then D.result = { t = os.clock(), res = a, info = b, dead = c } if D.onResult then D.onResult(a, b, c) end if Gun.mark and a ~= "no" and a ~= "rico" then Gun.mark(false, c ~= nil) end
		elseif kind == "back" and Fly.mac and Fly.mac.id == a then Fly.back(b)
		elseif kind == "back" and st and D.mac and D.mac.id == a then st = Drive.new(b) D.mac.cf = b
		elseif kind == "note" then Fly.note(a)
		elseif kind == "gust" then Fly.gust(a, b)
		elseif kind == "fix" then if D.mac and D.mac.id == a then D.fixing = { t = os.clock(), id = b, k = c } end end
	end
	local seat = MW.E.seat
	MW.E.seat = function(id, list)
		seat(id, list)
		local m = MW.All[id]
		if not m then return end
		local mine = table.find(list, me.UserId)
		if mine and (D.mac ~= m or D.seat ~= mine) then sit(m, mine)
		elseif mine then role(m, mine) changed:Fire()
		elseif D.mac == m then stand() end
	end
	local gone = MW.E.gone MW.E.gone = function(id) if D.mac and D.mac.id == id then stand() end gone(id) end

	function D.use() -- клавиша E: сесть, выйти, в воздухе прыгнуть
		if D.mac and D.mac.c.air and D.mac.cf.Y - Ground.height(D.mac.cf.X, D.mac.cf.Z) > 9 then -- в воздухе: держать, чтобы прыгнуть с парашютом
			local m, t = D.mac, os.clock()
			D.eject = t
			task.delay(0.9, function() if D.eject == t and D.mac == m then D.eject = nil ev:FireServer("leave") end end)
		elseif D.mac then ev:FireServer("leave") elseif D.near then ev:FireServer("enter", D.near.id) end
	end
	local function group() local c = D.mac.c return c.kind == "plane" and "p_" or c.air and "h_" or "t_" end
	D.group = group
	UIS.InputBegan:Connect(function(i, gp)
		if Keys.lost(i, gp) or Keys.open then return end
		if Keys.is(i, "use") then D.use() return end
		if not D.mac then return end
		local p = group()
		if Keys.is(i, p .. "seat") then ev:FireServer("swap") return end
		if Keys.is(i, p .. "fire") then D.trigger = true
		elseif Keys.is(i, p .. "aim") then if p == "t_" then D.sight = not D.sight and D.hold ~= nil else D.sight = D.hold ~= nil or D.mac.c.kind == "plane" end zoom = 1 -- на земле прицел включается и выключается нажатием
		elseif Keys.is(i, p .. "heat") then Heat.toggle()
		elseif D.mac.c.air and Keys.is(i, p .. "cab") then if Cab.has(D.mac) then Cab.toggle() end
		elseif D.hold == "main" or D.mac.c.air and D.seat == 1 then for n = 1, 6 do if Keys.is(i, p .. n) then D.pick(n) end end end
	end)
	UIS.InputEnded:Connect(function(i)
		if Keys.is(i, "use") then D.eject = nil end
		local p = D.mac and group() or "t_"
		if Keys.is(i, p .. "fire") then D.trigger = false elseif p ~= "t_" and Keys.is(i, p .. "aim") then D.sight = false end
	end)
	-- колёсико: в прицеле меняет кратность, снаружи приближает и отдаляет камеру
	UIS.InputChanged:Connect(function(i)
		if not D.mac or Keys.open or i.UserInputType ~= Enum.UserInputType.MouseWheel then return end
		D.wheel(i.Position.Z > 0 and 1 or -1)
	end)
	function D.wheel(n)
		local ground = D.mac and not D.mac.c.air and D.hold ~= nil
		local near = D.mac and D.mac.c.kind == "heli" and 0.86 or 0.72 -- у вертолёта ближе нельзя: хвостовой винт лезет в камеру
		if D.sight and D.mac and D.mac.c.lob and D.hold == "main" then Aim.wheel(n) return end -- вид сверху: выше и ниже
		if D.sight then
			if ground and zoom + n < 1 then D.sight = false return end -- отдалил до конца: вышел из прицела
			zoom = math.clamp(zoom + n, 1, 3)
		elseif ground and n > 0 and D.back <= near + 0.001 then D.sight, zoom = true, 1 -- приблизил до конца: вошёл в прицел
		else D.back = math.clamp(D.back * 0.9 ^ n, near, 1.6) end
	end
	D.key = function(k, on) Keys.down[type(k) == "string" and k or k.Name] = on or nil end -- кнопки телефона и проверка
	D.look = function(y, p) if Fly.mac then return Fly.look(y, p) end if y then yaw, pitch = y, p end return yaw, pitch end

	Run:BindToRenderStep("drive", Enum.RenderPriority.Camera.Value + 3, function(dt)
		dt = math.min(dt, 0.1)
		local m = D.mac
		if not m then
			-- ближайшая машина, в которую можно сесть
			local h = me.Character and me.Character:FindFirstChild("HumanoidRootPart")
			local best, bd = nil, 15
			if h then for _, q in MW.All do if not q.dead and table.find(q.seats, 0) then local d = Air.near(q.c, q.cf, h.Position) if d < bd then best, bd = q, d end end end end
			if best ~= D.near then D.near = best changed:Fire() end
			return
		end
		if cam.CameraType ~= Enum.CameraType.Scriptable then cam.CameraType = Enum.CameraType.Scriptable end -- зал или меню могли вернуть обычную камеру
		if Fly.mac == m and D.seat == 1 then Fly.step(m, dt) return end
		local mods, c = m.mods, m.c
		local thr = workspace:GetAttribute("Hold") and 0 or Keys.axis("t_fwd", "t_back") -- до начала боя моторы молчат
		local steer = Keys.axis("t_left", "t_right")
		if m.toss then if st then tossed = true end
		elseif st then
			if tossed then tossed = false st = Drive.new(m.cf) st.n = Ground.normal(m.cf.X, m.cf.Z) end -- взрыв отбросил машину: дальше едем с нового места
			local b = m.spec.parts[1].b
			if Keys.on("t_fix") and thr == 0 and math.abs(st.v) < 1 and os.clock() > (D.fixT or 0) then D.fixT = os.clock() + 1 ev:FireServer("fix") end
			local was = st.yaw
			local hit = Drive.step(st, c, { thr = thr, steer = steer, brake = Keys.on("t_brake"), left = mods.trackL <= 0, right = mods.trackR <= 0, dead = mods.engine <= 0 or mods.driver <= 0 }, dt, W, b.nz * m.spec.cell * 0.42, b.nx * m.spec.cell * 0.4)
			if hit > 12 then Fx.shake = math.max(Fx.shake or 0, math.min(hit / 24, 1.6)) if hit > 27 then ev:FireServer("fall", hit) end end
			m.cf = Drive.cf(st) m.v = st.v
			if c.body and m.tilt then m.cf *= CFrame.Angles(m.tilt, 0, 0) end
			-- башня Абрамса или Леопарда упёрлась, а корпус поворачивают туда же: башня и взгляд едут вместе с корпусом. Мышь назад, и башня снова держит точку
			if c.arc and D.hold == "main" and steer ~= 0 and not D.locked and D.stop then
				local d = (st.yaw - was + math.pi) % (2 * math.pi) - math.pi
				if d * D.stop > 0 and math.abs(m.yaw) > math.rad(c.arc) - 0.02 and D.past > -0.02 then yaw += D.stop * math.clamp(math.abs(d) - (D.past - 0.01), 0, math.abs(d)) end
			end
		end
		-- взгляд
		UIS.MouseBehavior = Keys.open and Enum.MouseBehavior.Default or Enum.MouseBehavior.LockCenter
		local map = D.sight and c.lob ~= nil and D.hold == "main" -- артиллерия целится сверху
		if not map then Aim.at = nil end
		local fov = map and 50 or D.sight and (zoom == 1 and 26 or zoom == 2 and 13 or 7) or 70
		local dm = UIS:GetMouseDelta()
		local G = group()
		local sens = math.rad(0.28) * fov / 70 * Keys.sens(G)
		local turn = math.rad(75) * math.min(fov / 70 * 1.4, 1) * dt -- стрелками
		if map then
			dm = V2(dm.X * Keys.sens(G) + Keys.axis(G .. "lr", G .. "ll") * 600 * dt, dm.Y * Keys.sens(G) + Keys.axis(G .. "ld", G .. "lu") * 600 * dt)
		else yaw += Keys.axis(G .. "ll", G .. "lr") * turn - dm.X * sens pitch = math.clamp(pitch + Keys.axis(G .. "lu", G .. "ld") * turn - dm.Y * sens * Keys.flip(G), -0.9, 1.1) end
		local look = CFrame.fromOrientation(pitch, yaw, 0)
		local bs = Mech.bases(m.spec, MW.pose(m))
		local from
		local cab = c.air and D.seat == 2 and D.hold == "main" and Cab.on and Cab.has(m) and not D.sight and not D.free -- стрелок вертолёта
		if not cab then Cab.hide() end
		local mapAt = nil
		if map then
			local v v, mapAt = Aim.view(m, dm, dt)
			from, look = v.Position, v
			local d = mapAt - m.cf.Position yaw = math.atan2(-d.X, -d.Z) pitch = -0.12 -- вышел из вида сверху: смотрим туда же
		elseif cab then from, look = Cab.view(m, look.LookVector, nil, dt)
		elseif D.sight then from = D.hold == "mg" and bs.mg * V(0, 1.1, 0.6) or c.air and mount(m, m.yaw) * V(0, -1.2, -1) or bs.gun * V(0, 0.9, 1.2)
		else
			local focus = m.cf.Position + V(0, c.kind == "tank" and 10.5 or 11.5, 0)
			from = focus - look.LookVector * D.away(c, dt)
			local g = Ground.height(from.X, from.Z) + 1.2
			if from.Y < g then from = V(from.X, g, from.Z) end
			local r = Ray.hit(focus, from - focus, true, true)
			if r then from = r.Position + r.Normal * 0.5 end
			local _, mh = MW.ray(focus, from, m.id)
			if mh then from = focus + (from - focus) * math.max(mh.t - 0.06, 0.2) end
		end
		local hide = D.sight and not map
		if (m.view.model.Parent ~= nil) == hide then m.view.model.Parent = not hide and MW.home or nil end
		local sh = Fx.shake or 0
		if D.free then cam.CFrame = D.free else cam.CFrame = CFrame.new(from) * look.Rotation * CFrame.Angles((math.random() - 0.5) * sh * 0.014, (math.random() - 0.5) * sh * 0.014, 0) end
		cam.FieldOfView += (fov - cam.FieldOfView) * math.min(dt * 14, 1)
		-- точка прицела
		local far = look.LookVector * 7600
		local start = D.sight and from or from + look.LookVector * ((D.awayNow or c.cam) * 0.7)
		local r = not mapAt and Ray.any(start, far, D.rpl or {}) or nil
		local aim = r and r.Position or start + far
		local om, oh = nil, nil
		if not mapAt then om, oh = MW.ray(start, aim, m.id) end
		if oh then aim = oh.pos end
		if mapAt then aim = mapAt r = r or oh or true
		elseif not r and not oh and Aim.lead then aim = start + look.LookVector * (Aim.lead - start).Magnitude end -- по самолёту: стволы сходятся на его дальности
		D.aim = aim D.over = om
		-- дальность для пушки: до того, на что смотрим. Прицел соскочил в небо: ещё немного держим прежнюю
		if r or oh then D.far, D.farT = (aim - muzzle(m).Position).Magnitude, os.clock() elseif D.far and os.clock() - D.farT > 0.7 then D.far = nil end
		-- башня или пулемёт догоняет взгляд
		D.gun, D.off = nil, 0
		D.locked = not c.air and D.hold ~= nil and not map and Keys.on("t_lock") -- ПКМ зажата: башня и пулемёт стоят, осматривается только камера
		if D.hold == "main" then
			if D.locked then D.gun = gunAt(m) else D.swing(m, aim, dt) end
			if not c.air then Aim.step(m, bs.gun and bs.gun.Position or from, look.LookVector, dt) end
			if D.trigger or Keys.down.ButtonR2 then D.fire(1) end
			if Keys.on("t_second") then D.fire(2) end
			if not c.guns[1].mg and not c.guns[1].salvo and D.trigger and nextMain > os.clock() then D.trigger = false end
		elseif D.hold == "mg" then -- пулемёт на крыше крутится кругом
			local p = MW.pose(m) p.myaw = 0 p.mpitch = 0
			local l = Mech.bases(m.spec, p).mg:PointToObjectSpace(aim)
			local dy = (math.atan2(-l.X, -l.Z) - m.myaw + math.pi) % (2 * math.pi) - math.pi
			if not D.locked then
				m.myaw = (m.myaw + math.clamp(dy, -2.6 * dt, 2.6 * dt) + math.pi) % (2 * math.pi) - math.pi
				local wp = math.clamp(math.atan2(l.Y, math.sqrt(l.X * l.X + l.Z * l.Z)), -0.3, 1.05)
				m.mpitch += math.clamp(wp - m.mpitch, -1.8 * dt, 1.8 * dt)
				D.off = math.abs(dy)
			end
			D.gun = gunAt(m, true)
			if D.trigger then D.fire(3) end
		end
		MW.place(m)
		local t = os.clock()
		if t - lastSend > 1 / 15 then
			lastSend = t
			if m.toss then elseif st then pos:FireServer(m.cf, m.yaw, m.pitch, st.v) elseif D.hold == "mg" then pos:FireServer("aim", m.myaw, m.mpitch) elseif D.hold == "main" then pos:FireServer("aim", m.yaw, m.pitch) end
		end
	end)
end
return D
