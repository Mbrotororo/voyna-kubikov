-- Оружие у игрока: кнопки, стрельба, прицел, перезарядка, гранаты, лечение, ходьба с ранами.
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Guns = require(RS.Shared.Guns)
local Belt = require(RS.Shared.Belt)
local Ups = require(RS.Shared.Ups)
local View = require(script.Parent.GunView)
local Anim = require(script.Parent.GunAnim)
local Fx = require(script.Parent.GunFx)
local Ray = require(script.Parent.GunRay)
local Snd = require(script.Parent.GunSound)
local Keys = require(script.Parent.UiKeys)
local Gun = { order = 50, id = "", ammo = {}, spare = {}, count = {}, aim = false, down = false, third = false }
local V = Vector3.new
local cam = workspace.CurrentCamera
local act, look, seq = nil, nil, 0
local cur = nil -- действие: { kind, t, T, … }
local nextShot, sprint, heat = 0, false, 0
local Recoil = require(RS.Shared.Recoil)
local kickP, kickY, backP, backY = 0, 0, 0, 0
local burst, burstT, lastP = 0, 0, 0 -- который выстрел подряд; наклон взгляда в прошлом кадре
local hit = { p = 0, was = 0, vp = 0, r = 0, vr = 0, z = 0 } -- удар в плечо: голова дёргается и сама встаёт на место, прицел не сбивает
local changed = Instance.new("BindableEvent")
Gun.Changed = changed.Event -- для виджетов: сменилось оружие, патроны, прицел

local function g() return Gun.id ~= "" and Ups.gun(Gun.id, Ups.of(me, Gun.id)) or nil end
local function ch() return me.Character end
local function alive() local h = ch() and ch():FindFirstChildOfClass("Humanoid") return h and h.Health > 0 end
local function wound(l) local c = ch() return c and c:GetAttribute("w_" .. l) == 1 end
local function lost(l) local c = ch() return c and (c:GetAttribute("w_" .. l) or 0) >= 3 end
Gun.lost = lost

function Gun.take(id)
	if lost("larm") or lost("rarm") then id = "" end -- без руки оружие не удержать
	if id == Gun.id or not alive() then return end
	Gun.id = id cur = { kind = "equip", t = 0, T = 0.38 } Snd.here("handle", 75, 1.1) Gun.aim = false Gun.down = false
	View.equip(id) act:FireServer("take", id) changed:Fire()
end
function Gun.reload()
	local q = g()
	if not q or not q.mag or cur or Gun.ammo[q.id] >= q.mag or (Gun.spare[q.id] or 0) <= 0 then return end
	cur = { kind = "reload", t = 0, T = q.reload, empty = Gun.ammo[q.id] == 0 }
	act:FireServer("reload", q.id) changed:Fire()
end
local function spray(dir, deg, r)
	local a, k = r:NextNumber() * math.pi * 2, math.sqrt(r:NextNumber()) * math.rad(deg)
	return (CFrame.lookAt(Vector3.zero, dir) * CFrame.Angles(math.sin(a) * k, math.cos(a) * k, 0)).LookVector
end
-- летящие пули одного выстрела. Дробь у всех одинаковая: разброс считается от seed
function Gun.bullets(q, from, dir, seed, mine, sq, skip, muz, tg)
	local n = q.pellets or 1
	local r = Random.new(seed)
	for i = 1, n do
		local d = n > 1 and spray(dir, 2.4, r) or dir
		local b = { pos = from, from = muz or from, vel = d * q.speed, g = q, mine = mine, seq = sq, skip = skip, tracer = q.kind == "gun" and q.style ~= "flame" and (seed % 3 == 0 or q.style == "box" and seed % 2 == 0) }
		if tg and Gun.homing and q.seek then Gun.homing(b, q, tg, seed) end
		Fx.shot(b)
	end
end
local function skipList() return { Fx.home, cam, ch() } end

local function shoot(q)
	if workspace:GetAttribute("Hold") then Gun.down = false return end -- бой ещё не начался
	if Gun.ammo[q.id] <= 0 then
		if (Gun.spare[q.id] or 0) <= 0 then Snd.here("click", 170, 1.5) end
		if (Gun.spare[q.id] or 0) > 0 then Gun.reload() end
		Gun.down = false
		return
	end
	if cur then if cur.kind == "reload" and q.style == "pump" then cur = nil else return end end
	local t = os.clock()
	if t < nextShot then return end
	local tg = nil
	if Gun.lockOn then tg = Gun.lockOn(q) end
	if tg == false then Gun.down = false nextShot = t + 0.5 Snd.here("click", 170, 1.5) Gun.note = Gun.aim and "нет захвата" or "сначала прицелься" changed:Fire() return end
	nextShot = t + 60 / (q.rpm or 60)
	seq += 1
	Gun.ammo[q.id] -= 1
	local a = View.st.a
	heat = math.min(heat + 0.16, 1)
	local sp = q.hip + (q.sharp - q.hip) * a
	sp *= 1 + heat * (1 - a) * 0.8 + View.st.move * (1 - a * 0.5) * 0.7 + ((wound("rarm") or wound("larm")) and 0.8 or 0)
	local seed = math.random(1, 1e6)
	local dir = spray(cam.CFrame.LookVector, sp, Random.new(seed + 7))
	local from = cam.CFrame.Position
	act:FireServer("shot", q.id, seq, from, dir, seed, tg)
	View.fire(q)
	local mz = Gun.third and Gun.bodyMuzzle and Gun.bodyMuzzle() or View.muzzle
	Gun.bullets(q, from, dir, seed, true, seq, skipList(), mz.Position, tg)
	if not View.scoped then Fx.muzzle(mz, q, true) end
	Snd.shot(q.id, mz.Position, true)
	if q.style == "pump" then Snd.here("pump", 170, 1.1, 0.18) elseif q.knob then Snd.here("bolt", 170, 0.92, 0.34) Snd.here("bolt", 150, 1.08, 0.62) end
	if q.kind == "launch" then Fx.backblast(mz, 4.6) end
	-- гильза
	if q.shell and not Gun.third then
		task.delay(q.style == "pump" and 0.3 or 0.02, function()
			local G = View.G
			local side = q.eject.X < 0 and -1 or 1
			Fx.shell(q.shell, q.size, G * CFrame.new(q.eject), G:VectorToWorldSpace(V(side * (7 + math.random() * 4), 5 + math.random() * 3, 1.5 + math.random() * 2)))
		end)
	end
	-- отдача уводит взгляд вверх и вбок, часть сама возвращается
	local k = (1 - a * 0.25) * (View.st.move > 0.3 and 1.15 or 1)
	if (wound("rarm") or wound("larm")) then k *= 1.35 end
	burst = math.max(burst - math.max(t - burstT - 60 / (q.rpm or 60) * 1.25, 0) * 11, 0) + 1 burstT = t -- пауза в стрельбе успокаивает ствол
	local up, side, back = Recoil.step(q, math.floor(burst))
	kickP += up * k kickY += side * k backP += up * k * back backY += side * k * back
	local jolt = math.min(q.kick.X, 5)
	hit.vp += jolt * 9 hit.vr += (math.random() < 0.5 and -1 or 1) * (0.5 + math.random() * 0.5) * jolt * 13 hit.z = math.min(hit.z + q.kick.Z * 0.35, 0.3)
	Fx.shake = math.max(Fx.shake or 0, q.kick.X * 0.12)
	changed:Fire()
	if Gun.ammo[q.id] == 0 and (Gun.spare[q.id] or 0) > 0 then task.delay(0.35, function() if g() == q and not cur then Gun.reload() end end) end
end

local function ray(dist): any return Ray.any(cam.CFrame.Position, cam.CFrame.LookVector * dist, skipList()) end
local function strike(q)
	local r = ray(11)
	local mr = Fx.extra and Fx.extra({ pos = cam.CFrame.Position }, cam.CFrame.LookVector * 11, r and r.Distance or 11)
	if mr then Fx.armor(mr.Position, mr.Normal, cam.CFrame.LookVector, false) if q.id ~= "saw" then Snd.at(mr.Position, q.id == "hammer" and "bang" or "clank", 260, 1, 30) end act:FireServer("melee", q.id, mr.Position) return end
	if not r then return end
	local m = type(r) ~= "table" and Fx.human(r.Instance) or nil
	Fx.impact(type(r) == "table" and r or r.Instance, r.Position, r.Normal, cam.CFrame.LookVector, q.id == "hammer")
	if q.id == "hammer" then Snd.at(r.Position, "sledge", 320, 0.9, 40) elseif q.id == "wrench" or q.id == "mpl50" then Snd.at(r.Position, "clank", q.id == "mpl50" and 130 or 200, 1.2, 26) end
	act:FireServer("melee", q.id, m and r.Position or r.Position - r.Normal * 0.4, m, m and r.Instance.Name)
end
local lastSwing = 1
local function use(q)
	if cur or q.kind ~= "heal" and workspace:GetAttribute("Hold") then return end
	if q.kind == "melee" then
		if q.id == "saw" then
			if os.clock() >= nextShot then nextShot = os.clock() + q.use strike(q) end
			return
		end
		-- удары кувалдой случайные, один и тот же подряд не выпадает
		local var = q.id == "m9knife" and math.random(1, 2) or q.id == "hammer" and (lastSwing - 1 + math.random(1, Anim.SWINGS - 1)) % Anim.SWINGS + 1 or 1
		if q.id ~= "saw" then Snd.here("whiz", q.id == "hammer" and 110 or 80, q.id == "hammer" and 0.42 or 0.6, q.id == "hammer" and 0.18 or 0.08) end -- взмах рассекает воздух
		lastSwing = var act:FireServer("swing", q.id, var)
		cur = { kind = q.id, t = 0, T = q.use, var = var, at = Anim.HIT[q.id], fn = function() strike(q) View.st.vr -= 12 Fx.shake = math.max(Fx.shake or 0, 0.35) end }
	elseif q.kind == "throw" then
		if (Gun.count[q.id] or 0) <= 0 then return end
		Snd.here("click", 140, 1.6, q.use * 0.3) Snd.here("cloth", 60, 1.5, q.use * 0.55)
		cur = { kind = "throw", t = 0, T = q.use, at = Anim.THROW, next = Gun.count[q.id] > 1, fn = function()
			seq += 1
			local from = cam.CFrame.Position + cam.CFrame.LookVector * 1.2
			local d = (cam.CFrame.LookVector + V(0, 0.16, 0)).Unit
			local vel = d * q.speed
			act:FireServer("throw", q.id, seq, from, d)
			Gun.count[q.id] -= 1 changed:Fire()
			Fx.shot({ pos = from, from = from, vel = vel, g = q, mine = true, seq = seq, skip = skipList() })
		end }
	elseif q.kind == "heal" then
		if (Gun.count[q.id] or 0) <= 0 then return end
		local c, limb = ch(), nil
		local r = ray(8)
		local who = r and Fx.human(r.Instance) or c
		if who ~= c and q.id == "bandage" then local any = false for _, l in { "lleg", "rleg", "body", "head", "rarm", "larm" } do any = any or who:GetAttribute("w_" .. l) == 1 end if not any then who = c end end
		if q.id == "bandage" then
			for _, l in { "lleg", "rleg", "body", "head", "rarm", "larm" } do if who:GetAttribute("w_" .. l) == 1 then limb = l break end end
			if not limb then Gun.note = "ран нет" changed:Fire() return end
		end
		cur = { kind = q.id, t = 0, T = q.use, limb = limb, hold = true }
		if q.id == "bandage" then Snd.here("cloth", 130, 1, 0.25) Snd.here("cloth", 110, 1.15, 1.4) else Snd.here("click", 130, 0.8, 0.15) Snd.here("handle", 80, 1, 0.5) Snd.here("cloth", 110, 1, 1.5) end
		act:FireServer("heal", q.id, limb, who ~= c and who or nil)
	elseif q.kind == "mine" then
		if (Gun.count[q.id] or 0) <= 0 then return end
		local r = ray(9)
		if not r or r.Normal.Y < 0.7 then return end
		cur = { kind = "mine", t = 0, T = q.use, at = 0.8, fn = function() act:FireServer("mine", r.Position, r.Normal) Gun.count[q.id] -= 1 changed:Fire() end }
	end
end

-- оружия и пехотных панелей сейчас быть не должно: сидит в любой технике, стоит в зале или в ангаре
function Gun.away(): boolean
	local c = me.Character
	return Gun.off == true or c ~= nil and c:GetAttribute("In") ~= nil or not alive() -- погиб: ни оружия, ни плашек до возрождения
end
-- сел в технику: оружие убрано, кнопки и камеру ведёт MachineDrive
function Gun.setOff(on)
	Gun.off = on Gun.down = false Gun.aim = false cur = nil View.hidden = on or Gun.third
	if on then local fov = 70 cam.FieldOfView = fov UIS.MouseDeltaSensitivity = 1 View.step(0.016, cam.CFrame, { speed = 0, dx = 0, dy = 0 }) else Gun.setThird(Gun.third) end
end
function Gun.press(on)
	Gun.down = on
	local q = g()
	if not on then if cur and cur.hold and cur.kind ~= "bandage" and false then cur = nil end return end
	if not q or not alive() then return end
	if q.mag then shoot(q) else use(q) end
end
function Gun.setAim(on)
	local q = g()
	on = on and q ~= nil and q.aim ~= nil
	if on == Gun.aim then return end
	Gun.aim = on act:FireServer("aim", on) changed:Fire()
end
function Gun.setThird(on)
	Gun.third = on View.hidden = on
	me.CameraMode = on and Enum.CameraMode.Classic or Enum.CameraMode.LockFirstPerson
	me.CameraMinZoomDistance = on and 8 or 0.5 me.CameraMaxZoomDistance = on and 8 or 0.5
	local h = ch() and ch():FindFirstChildOfClass("Humanoid")
	if h then h.CameraOffset = on and V(1.9, 0.6, 0) or Vector3.zero end
end

-- ячейки с 1 по 6: что в них лежит, игрок выбрал в магазине. Повторное нажатие на аптечку достаёт бинты
function Gun.slot(n)
	local l = Belt.of(me)
	local id = l[n]
	if id then Gun.take(id == Gun.id and Belt.pair(l, id) or id) end
end

local sawS, sawR
function Gun.start()
	act = RS:WaitForChild("GunAct") look = RS:WaitForChild("GunLook")
	for _, q in Guns.List do Gun.ammo[q.id] = q.mag Gun.spare[q.id] = q.spare Gun.count[q.id] = q.count end
	RS:WaitForChild("GunAmmo").OnClientEvent:Connect(function(a, s, c)
		for k, v in s do Gun.spare[k] = v end
		for k, v in c do Gun.count[k] = v end
		for k, v in a do if not (cur == nil and k == Gun.id and Gun.down) then Gun.ammo[k] = v end end
		changed:Fire()
	end)
	me.CameraMode = Enum.CameraMode.LockFirstPerson
	if not View.init() then warn("[Gun] нет моделей оружия: запусти tools/studio/lua.sh guns.luau Edit") end
	Fx.onHit = function(b, r, m)
		if b.g.kind == "throw" then act:FireServer("land", b.seq, b.pos) return end
		if not r then act:FireServer("hit", b.seq, b.pos) return end
		if type(r) == "table" then act:FireServer("hit", b.seq, r.Position, nil, r.part, r.mc, r.cell) return end
		act:FireServer("hit", b.seq, m and r.Position or r.Position - r.Normal * (b.g.kind == "launch" and 0.5 or 0.3), m, m and r.Instance.Name)
	end
	local function spawned(c)
		task.wait(0.1)
		cur = nil
		task.spawn(function() if not me:HasAppearanceLoaded() then me.CharacterAppearanceLoaded:Wait() end task.wait(0.3) if ch() == c then View.dress(c) end end)
		local l = Belt.of(me)
		local id = Gun.id ~= "" and Belt.at(l, Gun.id) and Gun.id or l[1]
		Gun.id = "" for _, q in Guns.List do Gun.ammo[q.id] = q.mag Gun.spare[q.id] = q.spare Gun.count[q.id] = q.count end
		Gun.take(id)
		for _, l in { "larm", "rarm" } do c:GetAttributeChangedSignal("w_" .. l):Connect(function() if c == ch() and lost(l) then Gun.setAim(false) Gun.down = false cur = nil Gun.take("") end end) end
	end
	me.CharacterAdded:Connect(spawned)
	if ch() then task.spawn(spawned, ch()) end
	me:GetAttributeChangedSignal("slots"):Connect(function() -- переложил вещи: чего больше нет с собой, того нет и в руках
		local l = Belt.of(me)
		if Gun.id ~= "" and not Belt.at(l, Gun.id) then Gun.take(l[1]) end
		changed:Fire()
	end)

	UIS.InputBegan:Connect(function(i, gp)
		if Keys.lost(i, gp) or Gun.away() or Keys.open then return end
		if Keys.is(i, "g_fire") then Gun.press(true)
		elseif Keys.is(i, "g_aim") then Gun.setAim(true)
		elseif Keys.is(i, "g_reload") then Gun.reload()
		elseif Keys.is(i, "g_run") then sprint = true
		else for n = 1, 6 do if Keys.is(i, "g_" .. n) then Gun.slot(n) end end end
	end)
	UIS.InputEnded:Connect(function(i)
		if Keys.is(i, "g_fire") then Gun.press(false)
		elseif Keys.is(i, "g_aim") then Gun.setAim(false)
		elseif Keys.is(i, "g_run") then sprint = false end
	end)

	local lastLook, lookT, step, stepSide = 9, 0, 0, 1
	local base, low = 70, 0
	Run:BindToRenderStep("gun", Enum.RenderPriority.Camera.Value + 1, function(dt)
		if Gun.off then return end
		local c = ch()
		local root = c and c:FindFirstChild("HumanoidRootPart")
		local hum = c and c:FindFirstChildOfClass("Humanoid")
		local q = g()
		local sp = root and (root.AssemblyLinearVelocity * V(1, 0, 1)).Magnitude or 0
		-- ход и раны ног
		local leg = (wound("lleg") and 1 or 0) + (wound("rleg") and 1 or 0)
		local crawl = lost("lleg") or lost("rleg")
		low += ((crawl and alive() and 1 or 0) - low) * math.min(dt * 6, 1)
		local fast = sprint and not crawl and not Gun.aim and leg == 0 and not Gun.down and not (cur and cur.hold)
		if hum then
			local w = leg == 2 and 5 or leg == 1 and 7.5 or fast and 21 or Gun.aim and 8 or 13.5
			if q and (q.id == "m82" or q.id == "pkm" or q.id == "javelin" or q.id == "pkp" or q.id == "flame" or q.id == "gustaf") then w *= 0.85 end
			w *= c:GetAttribute("Speed") or 1
			if crawl then w = 3.2 end
			hum.WalkSpeed = w hum.JumpHeight = crawl and 0 or leg > 0 and 2.5 or 5.5
		end
		-- отдача: резко вверх, потом плавно назад
		local d = math.min(dt * 24, 1)
		local up, side = kickP * d, kickY * d
		kickP -= up kickY -= side
		-- игрок сам ведёт мышь вниз против отдачи: столько же не вернётся, иначе прицел уедет в землю
		local pitch = math.deg(math.asin(math.clamp(cam.CFrame.LookVector.Y, -1, 1)))
		if pitch < lastP then backP = math.max(backP - (lastP - pitch), 0) end
		local held = Gun.down and q and q.auto and q.mag and (Gun.ammo[q.id] or 0) > 0
		local down, home = held and 0 or backP * math.min(dt * 5, 1), held and 0 or backY * math.min(dt * 5, 1)
		backP -= down backY -= home
		for _ = 1, 2 do
			local h = math.min(dt, 0.05) / 2
			hit.vp += (-hit.p * 420 - hit.vp * 26) * h hit.p += hit.vp * h
			hit.vr += (-hit.r * 420 - hit.vr * 24) * h hit.r += hit.vr * h
		end
		hit.z *= math.exp(-14 * dt)
		local jump = 1 - View.st.a * (q and q.scope and 0.75 or 0.45) -- в прицеле голова прижата к прикладу
		-- взгляд помнит прошлый кадр, поэтому добавляем только разницу: сколько подбросило, столько и вернётся
		local bump = hit.p * jump - hit.was hit.was = hit.p * jump
		heat = math.max(heat - dt * 1.6, 0)
		local shake = Fx.shake or 0
		local arm = (wound("rarm") or wound("larm")) and 1 or 0
		local t = os.clock()
		local sw = Gun.aim and (q and q.scope and 0.1 or 0.05) * (1 + arm * 2.4) or arm * 0.06
		cam.CFrame *= CFrame.Angles(math.rad(up - down + bump) + math.cos(t * 1.1) * sw * dt * 0.09, math.rad(side - home) + math.sin(t * 0.8) * sw * dt * 0.09, 0)
		lastP = math.deg(math.asin(math.clamp(cam.CFrame.LookVector.Y, -1, 1)))
		-- хромота: взгляд проседает на больную ногу
		local limp = 0
		if leg > 0 and sp > 1 then step += dt * (leg == 2 and 5 or 6.4) limp = math.max(0, math.sin(step)) ^ 2 end
		View.st.limp = limp
		local roll = limp * (wound("lleg") and 1 or -1) * 0.022
		local look0 = cam.CFrame
		cam.CFrame = look0 * CFrame.new(0, -limp * 0.22 - low * 2.9, hit.z * jump) * CFrame.Angles((math.random() - 0.5) * shake * 0.012, (math.random() - 0.5) * shake * 0.012, math.rad(hit.r * jump) + roll + (math.random() - 0.5) * shake * 0.02)
		-- прицел приближает
		local a = View.st.a
		cam.FieldOfView = base + ((q and q.fov or base) - base) * a * a + (fast and sp > 15 and 4 or 0)
		UIS.MouseDeltaSensitivity = (1 + ((q and q.fov or base) / base * 0.95 - 1) * a) * Keys.sens("g_")
		-- действие
		if cur then
			if not cur.frozen then cur.t += dt end
			if q then Snd.hands(cur, q.style, q.id) end
			if cur.at and cur.t / cur.T >= cur.at then cur.at = nil cur.fn() end
			if cur.t >= cur.T then
				local was = cur cur = nil
				if was.kind == "reload" and q and q.style == "pump" and Gun.spare[q.id] > 1 and Gun.ammo[q.id] < q.mag - 1 and not Gun.down then Gun.ammo[q.id] = math.min(Gun.ammo[q.id] + 1, q.mag) Gun.spare[q.id] -= 1 Gun.reload() end
				changed:Fire()
			end
		end
		-- бензопила: тарахтит в руках, под нажимом ревёт
		local sawOn = q and q.id == "saw" and alive() and not Gun.off
		if sawOn and not sawS then sawS = Snd.loop(nil, "sawidle", 60, 1) sawR = Snd.loop(nil, "saw", 0, 1)
		elseif not sawOn and sawS then sawS:Destroy() sawR:Destroy() sawS, sawR = nil, nil end
		if sawS then Snd.tune(sawS, Gun.down and 0 or 60, 1) Snd.tune(sawR, Gun.down and 210 or 0, 1.05) end
		if Gun.down and q and alive() then if q.mag and q.auto then shoot(q) elseif q.id == "saw" then use(q) end end
		-- упёрлись в стену: оружие отводится назад
		local wallK = 0
		if q and not Gun.third and q.kind ~= "heal" then local L = q.slot == 2 and 1.9 or 3.0 local r = ray(L) if r and not Fx.human(r.Instance) then wallK = 1 - r.Distance / L end end
		local dm = UIS:GetMouseDelta()
		View.step(dt, look0, { act = cur and { kind = cur.kind, k = math.min(cur.t / cur.T, 1), empty = cur.empty, next = cur.next, limb = cur.limb, var = cur.var } or nil, aim = Gun.aim and not (cur and cur.kind ~= "equip"), speed = sp, run = fast and sp > 8, dx = dm.X, dy = dm.Y, wall = wallK, down = Gun.down, empty = q ~= nil and q.mag ~= nil and Gun.ammo[q.id] == 0, shake = q and q.id == "saw" and (Gun.down and 1.6 or 0.5) or (cur and cur.kind == "bandage" and cur.t / cur.T > 0.78 and cur.t / cur.T < 0.84) and 0.6 or 0 })
		if Gun.third and root then local lv = cam.CFrame.LookVector * V(1, 0, 1) if lv.Magnitude > 0.1 then root.CFrame = CFrame.lookAt(root.Position, root.Position + lv) end UIS.MouseBehavior = Enum.MouseBehavior.LockCenter end
		lookT += dt
		if lookT > 0.12 then lookT = 0 local p = math.asin(math.clamp(cam.CFrame.LookVector.Y, -1, 1)) if math.abs(p - lastLook) > 0.04 then lastLook = p look:FireServer(p) end end
	end)
	Gun.state = function() return cur end
	Gun.pose = function(c) cur = c end -- только для проверки: застыть в нужной доле движения
end
return Gun
