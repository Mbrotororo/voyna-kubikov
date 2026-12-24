-- Бойцы со стороны: оружие в руках, наклон к цели, перезарядка, хромота, повязки, кровь из ран. События боя с сервера тоже здесь.
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Guns = require(RS.Shared.Guns)
local Anim = require(script.Parent.GunAnim)
local Fx = require(script.Parent.GunFx)
local Snd = require(script.Parent.GunSound)
local Gun = require(script.Parent.Gun)
local View = require(script.Parent.GunView)
local Paint = require(script.Parent.MachinePaint)
local Men = { order = 55, All = {} }
local V, A = Vector3.new, Anim.A
local cam = workspace.CurrentCamera
local LIMBS = { "head", "body", "larm", "rarm", "lleg", "rleg" }

-- сустав: старый Motor6D или новый AnimationConstraint
local function joint(p, name)
	local j = p and p:FindFirstChild(name)
	if not j then return nil end
	if j:IsA("Motor6D") then return { j = j, c0 = j.C0, c1 = j.C1 } end
	if j:IsA("AnimationConstraint") and j.Attachment0 and j.Attachment1 then return { j = j, c0 = j.Attachment0.CFrame, c1 = j.Attachment1.CFrame } end
	return nil
end
local function set(q, p0, p1) if q then q.j.Transform = q.c0:Inverse() * p0:Inverse() * p1 * q.c1 end end

local function hold(o, id)
	if o.gun then o.gun:Destroy() o.gun = nil end
	o.id = id o.g = Guns.By[id]
	local art = RS:FindFirstChild("GunArt")
	local hand = o.m:FindFirstChild("RightHand")
	if not o.g or not art or not art:FindFirstChild(id) or not hand then return end
	local m = Instance.new("Model") m.Name = "Оружие"
	local body = nil
	o.off = {}
	for _, p in art[id]:GetChildren() do
		local c = p:Clone() c.Anchored = false c.CastShadow = p.Size.Magnitude > 0.6 Paint.flat(c, id) c.Parent = m
		if not body then body = c end
		o.off[c.Name] = { p = c, at = p.CFrame }
	end
	for _, q in o.off do local w = Instance.new("Weld") w.Part0 = hand w.Part1 = q.p w.Parent = q.p q.w = w end
	m.Parent = o.m
	o.gun = m
	if o.m == me.Character then for _, d in m:GetDescendants() do if d:IsA("BasePart") then d.LocalTransparencyModifier = Gun.third and 0 or 1 end end end
end

-- оторванная рука, нога, голова: часть отлетает целым блоком, на теле остаётся ровный срез
local PARTS = { larm = { "LeftUpperArm", "LeftLowerArm", "LeftHand" }, rarm = { "RightUpperArm", "RightLowerArm", "RightHand" }, lleg = { "LeftUpperLeg", "LeftLowerLeg", "LeftFoot" }, rleg = { "RightUpperLeg", "RightLowerLeg", "RightFoot" }, head = { "Head" } }
local CUT = Color3.fromRGB(88, 12, 11)
local function sever(o, l, flat)
	if o.gone[l] then return end
	o.gone[l] = true
	if o.wrap[l] then o.wrap[l]:Destroy() o.wrap[l] = nil end
	local mine = o.m == me.Character and not Gun.third
	local body = o.m:FindFirstChild((l == "lleg" or l == "rleg") and "LowerTorso" or "UpperTorso")
	local first = o.m:FindFirstChild(PARTS[l][1])
	if not body or not first then return end
	local list = {}
	for _, n in PARTS[l] do local p = o.m:FindFirstChild(n) if p then table.insert(list, p) end end
	if l == "head" then
		for _, a in o.m:GetChildren() do
			local h = a:IsA("Accessory") and a:FindFirstChild("Handle")
			local w = h and h:FindFirstChildWhichIsA("Weld")
			if h and (not w or w.Part1 == first or w.Part0 == first) then table.insert(list, h) end
		end
	end
	local side = (l == "larm" or l == "lleg") and -1 or 1
	-- отлетевшее
	local fly = Instance.new("Model") fly.Name = "Оторвано"
	local base = nil
	if not (flat and l == "head") then
		for _, p in list do
			local c = p:Clone()
			for _, d in c:GetDescendants() do if d:IsA("Motor6D") or d:IsA("Constraint") or d:IsA("Attachment") or d:IsA("Sound") then d:Destroy() end end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.Massless, c.LocalTransparencyModifier = false, true, false, false, false, 0
			for _, d in c:GetDescendants() do if d:IsA("BasePart") then d.LocalTransparencyModifier = 0 end end
			c.CFrame = p.CFrame c.Parent = fly
			if base then local w = Instance.new("WeldConstraint") w.Part0 = base w.Part1 = c w.Parent = c else base = c end
		end
		local cap = Instance.new("Part") cap.Size = V(first.Size.X * 0.84, 0.07, first.Size.Z * 0.84) cap.Color = CUT cap.Material = Enum.Material.SmoothPlastic cap.CanCollide = false cap.CanQuery = false cap.Massless = true
		cap.CFrame = first.CFrame * CFrame.new(0, (l == "head" and -1 or 1) * first.Size.Y / 2, 0) cap.Parent = fly
		local w = Instance.new("WeldConstraint") w.Part0 = base w.Part1 = cap w.Parent = cap
		fly.Parent = Fx.home
		base.AssemblyLinearVelocity = body.AssemblyLinearVelocity + body.CFrame.RightVector * side * (l == "head" and 2 or 9) + V((math.random() - 0.5) * 6, 13 + math.random() * 7, (math.random() - 0.5) * 6)
		base.AssemblyAngularVelocity = V(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 16
		game:GetService("Debris"):AddItem(fly, 25)
	end
	for _, p in list do
		p.Transparency = 1 p.CanQuery = false p.CanCollide = false
		for _, d in p:GetDescendants() do if d:IsA("BasePart") or d:IsA("Decal") then d.Transparency = 1 end end
	end
	-- срез на теле
	local k = Instance.new("Part") k.Name = "Срез" k.Color = CUT k.Material = Enum.Material.SmoothPlastic k.CanCollide, k.CanQuery, k.CanTouch, k.Massless, k.CastShadow = false, false, false, true, false
	local s = body.Size
	local at
	if l == "head" then
		if flat then k:Destroy() k = first:Clone() k:ClearAllChildren() k.Name = "Срез" k.Transparency = 0 k.CanCollide, k.CanQuery, k.CanTouch, k.Massless = false, false, false, true k.Size = first.Size * V(1.3, 0.24, 1.3) at = CFrame.new(0, s.Y / 2 + k.Size.Y / 2, 0)
		else k.Size = V(0.62, 0.07, 0.62) at = CFrame.new(0, s.Y / 2 + 0.03, 0) end
	elseif body.Name == "UpperTorso" then k.Size = V(0.07, first.Size.Y * 0.62, first.Size.Z * 0.84) at = CFrame.new(side * (s.X / 2 + 0.03), s.Y / 2 - first.Size.Y * 0.36, 0)
	else k.Size = V(first.Size.X * 0.84, 0.07, first.Size.Z * 0.84) at = CFrame.new(side * s.X * 0.25, -s.Y / 2 - 0.03, 0) end
	k.CFrame = body.CFrame * at k.LocalTransparencyModifier = mine and 1 or 0
	local w = Instance.new("Weld") w.Part0 = body w.Part1 = k w.C0 = at w.Parent = k
	k.Parent = o.m
	o.cut[l] = k
	Fx.blood(nil, k.Position, l == "head" and V(0, 1, 0) or body.CFrame.RightVector * side, 70)
end

local function wound(o, l)
	local v = o.m:GetAttribute("w_" .. l)
	if v and v >= 3 then sever(o, l, v == 4) return end
	local part = o.m:FindFirstChild(Guns.Wrap[l])
	if v == 2 and part and not o.wrap[l] then
		local w = Instance.new("Model") w.Name = "Повязка"
		local s = part.Size
		local f = part:FindFirstChild("Форма") -- поверх рукава или штанины
		if f and l ~= "head" and l ~= "body" then s = V(math.clamp(f.Size.X, s.X, s.X * 1.36), s.Y, math.clamp(f.Size.Z, s.Z, s.Z * 1.36)) end
		local n = l == "head" and 2 or l == "body" and 4 or 3
		local y0, len = l == "head" and s.Y * 0.1 or -s.Y * 0.36, l == "head" and s.Y * 0.28 or s.Y * 0.72
		for i = 1, n do
			local q = View.band() q.Anchored = false q.Massless = true
			local size, cf = View.bandAt(s, i, n, y0, len)
			q.Size = size q.CFrame = part.CFrame * cf
			if o.m == me.Character and not Gun.third then q.LocalTransparencyModifier = 1 end
			local k = Instance.new("WeldConstraint") k.Part0 = part k.Part1 = q k.Parent = q
			q.Parent = w
		end
		w.Parent = o.m
		o.wrap[l] = w
		for name, z in Guns.Limb do if z == l then local p = o.m:FindFirstChild(name) if p then for _, d in p:GetChildren() do if d.Name == "Пятно" then d:Destroy() end end end end end
	elseif v ~= 2 and o.wrap[l] then o.wrap[l]:Destroy() o.wrap[l] = nil end
end

local function joints(o)
	local P = o.P
	o.J = { waist = joint(P.UpperTorso, "Waist"), neck = joint(P.Head, "Neck"), rootj = joint(P.LowerTorso, "Root"), rs = joint(P.RightUpperArm, "RightShoulder"), re = joint(P.RightLowerArm, "RightElbow"), rw = joint(P.RightHand, "RightWrist"), ls = joint(P.LeftUpperArm, "LeftShoulder"), le = joint(P.LeftLowerArm, "LeftElbow"), lw = joint(P.LeftHand, "LeftWrist") }
end
local function join(m)
	if Men.All[m] then return end
	if not m:WaitForChild("RightHand", 6) or not m:WaitForChild("Humanoid", 6) then return end
	local P = {}
	for _, n in { "UpperTorso", "LowerTorso", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm", "LeftLowerArm", "LeftHand", "Head", "HumanoidRootPart" } do P[n] = m:WaitForChild(n, 3) end
	local o = { m = m, P = P, wrap = {}, gone = {}, cut = {}, drip = {}, cyc = 9, actT = 0, step = 0, off = {} }
	joints(o)
	m:GetAttributeChangedSignal("Dressed"):Connect(function() task.wait(0.2) joints(o) end) -- тело переоделось: суставы сдвинулись
	Men.All[m] = o
	hold(o, m:GetAttribute("Gun") or "")
	m:GetAttributeChangedSignal("Gun"):Connect(function() hold(o, m:GetAttribute("Gun") or "") end)
	m:GetAttributeChangedSignal("Swing"):Connect(function() o.swT = os.clock() o.sw = (m:GetAttribute("Swing") or 1) % 10 end)
	m:GetAttributeChangedSignal("Act"):Connect(function() o.act = m:GetAttribute("Act") o.actT = os.clock() end)
	for _, l in LIMBS do m:GetAttributeChangedSignal("w_" .. l):Connect(function() wound(o, l) end) wound(o, l) end
	m.Destroying:Once(function() Men.All[m] = nil end)
	m.AncestryChanged:Connect(function() if not m:IsDescendantOf(workspace) then Men.All[m] = nil end end)
end

-- рука из двух частей: S плечо, T кисть, всё в системе груди
local function bend(S, T, hint, l1, l2)
	local d = T - S
	local L = math.clamp(d.Magnitude, 0.2, l1 + l2 - 0.02)
	local n = d.Unit
	local x = math.clamp((l1 * l1 - l2 * l2 + L * L) / (2 * L), -l1, l1)
	local side = (hint - n * hint:Dot(n)).Unit
	return S + n * x + side * math.sqrt(math.max(l1 * l1 - x * x, 0)), S + n * L
end
local function bone(a, b, fwd) local y = (a - b).Unit local z = (fwd - y * fwd:Dot(y)).Unit return CFrame.fromMatrix(a, y:Cross(z), y, z) end -- верх кости в a, низ смотрит в b

-- Стойки с длинным оружием. Корпус и разворот плеч взяты с официальной анимации Roblox RifleAim (3972164452): грудь вправо, левое плечо вперёд, голова прямо.
-- tw: разворот корпуса, grip: где рукоять относительно груди, если бы она смотрела прямо. Кисти ставим сами на рукоять и цевьё, поэтому подходит любому оружию
local AIM = { tw = 50, grip = CFrame.new(0.42, 0.6, -0.68) }
local READY = { tw = 44, grip = CFrame.new(0.5, 0.16, -0.86) * CFrame.Angles(0, math.rad(4), 0) }
local REST = { tw = 30, grip = CFrame.new(0.62, -0.02, -0.86) * CFrame.Angles(0, math.rad(42), 0) * CFrame.Angles(math.rad(-30), 0, 0) }
local REST2 = CFrame.new(0.12, -0.35, -1.25) * CFrame.Angles(math.rad(-38), 0, 0)
local function pose(o, dt, near)
	local P, J, g = o.P, o.J, o.g
	if not g or not J.rs or not J.ls then return end
	local pitch = o.m:GetAttribute("Pitch") or 0
	o.pitch = (o.pitch or 0) + (pitch - (o.pitch or 0)) * math.min(dt * 12, 1)
	local aim = o.m:GetAttribute("Aim") and 1 or 0
	o.aim = (o.aim or 0) + (aim - (o.aim or 0)) * math.min(dt * 10, 1)
	o.cyc += dt
	-- корпус наклоняется вслед за взглядом
	local act = o.act
	local long = g.slot == 1 and g.kind == "gun" and not o.low
	-- не целится и не стреляет: оружие опущено поперёк груди, стволом вниз и влево; пистолет опущен перед собой
	local calm = aim == 0 and o.cyc > 2.2 and not act and not o.low and (g.slot == 2 or long)
	o.rest = (o.rest or 0) + ((calm and 1 or 0) - (o.rest or 0)) * math.min(dt * (calm and 5 or 16), 1)
	o.tw = (o.tw or 0) + ((long and act ~= "bandage" and act ~= "medkit" and (READY.tw + (AIM.tw - READY.tw) * o.aim) * (1 - o.rest) + REST.tw * o.rest or 0) - (o.tw or 0)) * math.min(dt * 12, 1)
	local twist = CFrame.Angles(o.pitch * 0.5, 0, 0) * CFrame.Angles(0, -math.rad(o.tw), 0)
	local chest = twist -- поворот груди; без сустава пояса корпус стоит прямо
	if J.waist then
		-- у манекенов анимации нет, и сустав хранит то, что мы записали: не накручиваем разворот второй раз
		local t = J.waist.j.Transform
		if not (o.wset and (t.Position - o.wset.Position).Magnitude < 1e-3 and t.LookVector:Dot(o.wset.LookVector) > 0.99999) then o.wbase = t end
		o.wset = o.wbase * twist
		J.waist.j.Transform = o.wset
	else chest = CFrame.identity end
	if J.neck then J.neck.j.Transform = twist.Rotation:Inverse() * CFrame.Angles(o.pitch * 0.85 - o.aim * 0.05, 0, -o.aim * 0.14) end
	local size = P.UpperTorso.Size
	local rs = J.rs.c0.Position
	local ls = J.ls.c0.Position
	local l1 = math.abs(J.rs.c1.Y) + math.abs(J.re.c0.Y)
	local l2 = math.abs(J.re.c1.Y) + math.abs(J.rw.c0.Y) + 0.12
	-- позы действий
	local k = 0
	local po = nil
	if act == "reload" and g.reload then
		k = math.min((os.clock() - o.actT) / g.reload, 1)
		local mg = o.off.mag
		po = Anim.reload[g.style] and Anim.reload[g.style](k, g, mg and mg.at.Position or g.grip, true)
	elseif act == "medkit" then k = math.min((os.clock() - o.actT) / g.use, 1) po = Anim.medkit(k, g)
	elseif g.kind == "melee" and Anim[g.id] and o.swT and os.clock() - o.swT < g.use then po = Anim[g.id]((os.clock() - o.swT) / g.use, g, o.sw) end
	local two = g.fore ~= nil or g.slot == 2
	local grip = g.slot == 2 and V(0.12, 0.42 + o.aim * 0.24, -1.5) or g.slot <= 3 and V(0.42 - o.aim * 0.16, 0.12 + o.aim * 0.42, -0.95) or V(0.75, -0.1, -1.0)
	if g.kind == "launch" then grip = V(0.55, 0.5, -1.05) end
	local G = CFrame.new(rs * V(0.35, 0.4, 0)) * CFrame.Angles(o.pitch * 0.55 + (o.low and 1.3 or 0), 0, 0) * CFrame.new(-rs * V(0.35, 0.4, 0)) * CFrame.new(grip)
	if long then -- положение задано относительно ног, переводим в систему повёрнутой груди
		local low = J.waist and V(0, J.waist.c1.Y, 0) or V(0, -0.8, 0)
		local up = CFrame.new(0.5, 0.5, 0) * CFrame.Angles(o.pitch, 0, 0) * CFrame.new(-0.5, -0.5, 0)
		G = (CFrame.new(low) * chest * CFrame.new(-low)):Inverse() * up * READY.grip:Lerp(AIM.grip, o.aim):Lerp(REST.grip, o.rest)
	end
	local kick = o.cyc < 0.14 and math.sin(o.cyc / 0.14 * math.pi) or 0
	G = G * CFrame.new(0, 0, kick * (g.kick and g.kick.Z or 0) * 0.8) * CFrame.Angles(kick * (g.kick and math.min(g.kick.X, 4) or 0) * 0.05, 0, 0)
	if Anim.rest[g.id] then G = G * Anim.rest[g.id] end
	if po and po.gun then G = G * po.gun end
	if o.rest > 0.01 and not long then G = G:Lerp(REST2, o.rest) end
	G = G * CFrame.new(-g.grip)
	local bandage = act == "bandage"
	local R, L = G * g.grip, nil
	if bandage then
		k = os.clock() * 7
		R = V(0.35 + math.cos(k) * 0.35, -1.25, -0.85 + math.sin(k) * 0.35) L = V(-0.35, -1.2, -0.8)
	elseif po and po.left then L = G * po.left
	elseif two then L = G * (g.slot == 2 and g.grip + V(-0.18, -0.06, 0) or g.fore + V(0, g.kind == "melee" and 0 or -0.16, 0)) end
	-- левая рука не достаёт до цевья: берётся ближе к себе
	if L and two and not bandage and not (po and po.left) then for _ = 1, 8 do if (L - ls).Magnitude < l1 + l2 - 0.05 then break end L += G.ZVector * 0.12 end end
	local E, T = bend(rs, R, V(0.7, -1, 0.25), l1, l2)
	local up = bone(rs, E, V(0, 0, 1)) local low = bone(E, T, V(0, 0, 1))
	local u1 = up * J.rs.c1:Inverse() -- CFrame частей в системе груди
	local function partOf(b, c1) return b * CFrame.new(-c1.Position) end
	u1 = partOf(up, J.rs.c1)
	local w1 = partOf(low, J.re.c1)
	set(J.rs, CFrame.identity, u1) set(J.re, u1, w1)
	if J.rw then J.rw.j.Transform = CFrame.identity end
	local handCf = w1 * J.rw.c0 * J.rw.c1:Inverse()
	if L then
		local E2, T2 = bend(ls, L, V(-0.7, -1, 0.1), l1, l2)
		local u2 = partOf(bone(ls, E2, V(0, 0, 1)), J.ls.c1)
		local w2 = partOf(bone(E2, T2, V(0, 0, 1)), J.le.c1)
		set(J.ls, CFrame.identity, u2) set(J.le, u2, w2)
		if J.lw then J.lw.j.Transform = CFrame.identity end
	end
	-- оружие в кисти
	local rel = handCf:Inverse() * G
	local slide = g.rpm and o.cyc < 0.1 and g.style ~= "pump" and not g.knob and math.sin(o.cyc / 0.1 * math.pi) or 0
	for n, q in o.off do
		local cf = q.at
		if n == g.slide then cf = CFrame.new(0, 0, slide * g.back) * cf elseif n == "mag" and po then if po.noMag then cf = CFrame.new(0, -400, 0) elseif po.mag then cf = po.mag * cf end end
		if bandage then cf = CFrame.new(0, 0, 0) * cf end
		q.w.C0 = bandage and CFrame.new(0, -0.2, 0) * cf or rel * cf
	end
	o.G = G
end
local function muzzle(o)
	if not o.G or not o.g then return nil end
	return o.P.UpperTorso.CFrame * o.G * CFrame.new(o.g.mz or V(0, 0, -0.5))
end

function Men.start()
	CS:GetInstanceAddedSignal("Man"):Connect(join)
	for _, m in CS:GetTagged("Man") do task.spawn(join, m) end
	Gun.bodyMuzzle = function() local o = Men.All[me.Character] return o and muzzle(o) or CFrame.new() end
	local E = {}
	function E.shot(m, id, from, dir, seed, tg)
		if m == me.Character or not m then return end
		local g, o = Guns.By[id], Men.All[m]
		if not g then return end
		if o then o.cyc = 0 end
		local mz = o and muzzle(o) or CFrame.lookAt(from, from + dir)
		mz = CFrame.lookAt(mz.Position, mz.Position + dir)
		local skip = { Fx.home, cam, m }
		if g.kind == "throw" then Fx.shot({ pos = from, from = from, vel = dir * g.speed, g = g, skip = skip }) return end
		Fx.muzzle(mz, g, false)
		Snd.shot(id, mz.Position, false)
		if g.kind == "launch" then Fx.backblast(mz, 4.6) end
		Gun.bullets(g, from, dir, seed, false, 0, skip, mz.Position, tg)
		if g.shell then Fx.shell(g.shell, g.size, mz * CFrame.new(0, 0, 1.6), mz.RightVector * 8 + V(0, 5, 0)) end
	end
	function E.blood(part, at, dir, dmg)
		if not part or not part.Parent then return end
		if part:IsDescendantOf(me.Character or game) then if Gun.hurt then Gun.hurt(dmg, dir) end if not Gun.third then Fx.shake = math.max(Fx.shake or 0, 0.7) end end
		Fx.blood(part, part.CFrame:PointToWorldSpace(at), dir, dmg)
	end
	function E.ping(part, at, dir) if part and at then local q = Instance.new("Part") q.Material = Enum.Material.Metal Fx.impact(q, at, dir and -dir or V(0, 1, 0), dir or V(0, 0, 1), false) q:Destroy() end end
	function E.fall(m, dead) if m == me.Character then Fx.shake = 1.8 if Gun.hurt then Gun.hurt(dead and 100 or 70) end end end
	function E.boom(p, r) Fx.boom(p, r) end
	function E.smoke(p, t) Fx.smoke(p, t) end
	function E.fire(p, t) Fx.fire(p, t) end
	function E.mark(head, dead) if Gun.mark then Gun.mark(head, dead) end end
	RS:WaitForChild("GunFx").OnClientEvent:Connect(function(l) for _, e in l do local f = E[e[1]] if f then task.spawn(f, table.unpack(e, 2)) end end end)

	Run.PreSimulation:Connect(function(dt)
		local c = cam.CFrame.Position
		for m, o in Men.All do
			local r = o.P.HumanoidRootPart
			local h = m:FindFirstChildOfClass("Humanoid")
			if not r or not r.Parent or not h or h.Health <= 0 or m:GetAttribute("In") then continue end
			local d = (r.Position - c).Magnitude
			if d < 700 and (m ~= me.Character or Gun.third or m:GetAttribute("Hall")) then pose(o, dt, d < 160) end
			-- хромота
			local ll, rl = m:GetAttribute("w_lleg") == 1, m:GetAttribute("w_rleg") == 1
			local sp = (r.AssemblyLinearVelocity * V(1, 0, 1)).Magnitude
			o.low = o.gone.lleg or o.gone.rleg
			if o.low and o.J.rootj then -- без ноги только ползком
				if sp > 0.6 then o.step += dt * 5 end
				local s = math.sin(o.step)
				o.J.rootj.j.Transform = CFrame.new(0, -1.75, 0.2) * CFrame.Angles(-1.36, 0, s * 0.09)
				if o.J.neck then o.J.neck.j.Transform = CFrame.Angles(1.0, 0, 0) end
				if not o.g then
					if o.J.rs then o.J.rs.j.Transform = CFrame.Angles(2.5 + s * 0.45, 0, 0.15) end
					if o.J.ls then o.J.ls.j.Transform = CFrame.Angles(2.5 - s * 0.45, 0, -0.15) end
				end
			elseif (ll or rl) and sp > 1 and o.J.rootj then
				o.step += dt * 6.4
				local s = math.max(0, math.sin(o.step)) ^ 2
				o.J.rootj.j.Transform = o.J.rootj.j.Transform * CFrame.new(0, -s * 0.28, 0) * CFrame.Angles(s * -0.14, 0, s * (ll and 0.2 or -0.2))
			end
			-- кровь капает из неперевязанных ран
			if d < 220 then
				for _, l in LIMBS do
					if m:GetAttribute("w_" .. l) == 1 and os.clock() > (o.drip[l] or 0) then
						o.drip[l] = os.clock() + 0.45 + math.random() * 0.7
						local p = m:FindFirstChild(Guns.Wrap[l])
						if p then Fx.drip(p) end
					elseif o.cut[l] and os.clock() > (o.drip[l] or 0) then
						o.drip[l] = os.clock() + 0.16 + math.random() * 0.2
						Fx.drip(o.cut[l])
					end
				end
			end
		end
	end)
	-- своё оружие в виде от третьего лица
	local was = nil
	Run.RenderStepped:Connect(function()
		if was == Gun.third then return end
		was = Gun.third
		local o = Men.All[me.Character]
		if o then for _, d in o.m:GetDescendants() do if d:IsA("BasePart") and (d:FindFirstAncestor("Повязка") or d:FindFirstAncestor("Оружие") or d.Name == "Срез") then d.LocalTransparencyModifier = Gun.third and 0 or 1 end end end
	end)
end
return Men
