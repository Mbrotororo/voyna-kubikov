-- Бойцы со стороны: оружие в руках, наклон к цели, перезарядка, хромота, повязки, кровь из ран. События боя с сервера тоже здесь.
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Guns = require(RS.Shared.Guns)
local Anim = require(script.Parent.GunAnim)
local Fx = require(script.Parent.GunFx)
local Gun = require(script.Parent.Gun)
local View = require(script.Parent.GunView)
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
		local c = p:Clone() c.Anchored = false c.CastShadow = p.Size.Magnitude > 0.6 c.Parent = m
		if not body then body = c end
		o.off[c.Name] = { p = c, at = p.CFrame }
	end
	for _, q in o.off do local w = Instance.new("Weld") w.Part0 = hand w.Part1 = q.p w.Parent = q.p q.w = w end
	m.Parent = o.m
	o.gun = m
	if o.m == me.Character then for _, d in m:GetDescendants() do if d:IsA("BasePart") then d.LocalTransparencyModifier = Gun.third and 0 or 1 end end end
end

local function wound(o, l)
	local v = o.m:GetAttribute("w_" .. l)
	local part = o.m:FindFirstChild(Guns.Wrap[l])
	if v == 2 and part and not o.wrap[l] then
		local w = Instance.new("Model") w.Name = "Повязка"
		local s = part.Size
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

local function join(m)
	if Men.All[m] then return end
	if not m:WaitForChild("RightHand", 6) or not m:WaitForChild("Humanoid", 6) then return end
	local P = {}
	for _, n in { "UpperTorso", "LowerTorso", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperArm", "LeftLowerArm", "LeftHand", "Head", "HumanoidRootPart" } do P[n] = m:WaitForChild(n, 3) end
	local o = { m = m, P = P, wrap = {}, drip = {}, cyc = 9, actT = 0, step = 0, off = {} }
	o.J = { waist = joint(P.UpperTorso, "Waist"), neck = joint(P.Head, "Neck"), rootj = joint(P.LowerTorso, "Root"), rs = joint(P.RightUpperArm, "RightShoulder"), re = joint(P.RightLowerArm, "RightElbow"), rw = joint(P.RightHand, "RightWrist"), ls = joint(P.LeftUpperArm, "LeftShoulder"), le = joint(P.LeftLowerArm, "LeftElbow"), lw = joint(P.LeftHand, "LeftWrist") }
	Men.All[m] = o
	hold(o, m:GetAttribute("Gun") or "")
	m:GetAttributeChangedSignal("Gun"):Connect(function() hold(o, m:GetAttribute("Gun") or "") end)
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

local function pose(o, dt, near)
	local P, J, g = o.P, o.J, o.g
	if not g or not J.rs or not J.ls then return end
	local pitch = o.m:GetAttribute("Pitch") or 0
	o.pitch = (o.pitch or 0) + (pitch - (o.pitch or 0)) * math.min(dt * 12, 1)
	local aim = o.m:GetAttribute("Aim") and 1 or 0
	o.aim = (o.aim or 0) + (aim - (o.aim or 0)) * math.min(dt * 10, 1)
	o.cyc += dt
	-- корпус наклоняется вслед за взглядом
	if J.waist then J.waist.j.Transform = J.waist.j.Transform * CFrame.Angles(o.pitch * 0.5, 0, 0) end
	if J.neck then J.neck.j.Transform = CFrame.Angles(o.pitch * 0.35 - o.aim * 0.05, 0, -o.aim * 0.14) end
	local size = P.UpperTorso.Size
	local rs = J.rs.c0.Position
	local ls = J.ls.c0.Position
	local l1 = math.abs(J.rs.c1.Y) + math.abs(J.re.c0.Y)
	local l2 = math.abs(J.re.c1.Y) + math.abs(J.rw.c0.Y) + 0.12
	-- позы действий
	local act, k = o.act, 0
	local po = nil
	if act == "reload" and g.reload then
		k = math.min((os.clock() - o.actT) / g.reload, 1)
		local mg = o.off.mag
		po = Anim.reload[g.style] and Anim.reload[g.style](k, g, mg and mg.at.Position or g.grip, true)
	elseif act == "medkit" then k = math.min((os.clock() - o.actT) / g.use, 1) po = Anim.medkit(k, g) end
	local two = g.fore ~= nil or g.slot == 2
	local grip = g.slot == 2 and V(0.12, 0.42 + o.aim * 0.24, -1.5) or g.slot <= 3 and V(0.42 - o.aim * 0.16, 0.12 + o.aim * 0.42, -0.95) or V(0.75, -0.1, -1.0)
	if g.kind == "launch" then grip = V(0.55, 0.5, -1.05) end
	local G = CFrame.new(rs * V(0.35, 0.4, 0)) * CFrame.Angles(o.pitch * 0.55, 0, 0) * CFrame.new(-rs * V(0.35, 0.4, 0)) * CFrame.new(grip)
	local kick = o.cyc < 0.14 and math.sin(o.cyc / 0.14 * math.pi) or 0
	G = G * CFrame.new(0, 0, kick * (g.kick and g.kick.Z or 0) * 0.8) * CFrame.Angles(kick * (g.kick and g.kick.X or 0) * 0.03, 0, 0)
	if Anim.rest[g.id] then G = G * Anim.rest[g.id] end
	if po and po.gun then G = G * po.gun end
	G = G * CFrame.new(-g.grip)
	local bandage = act == "bandage"
	local R, L = G * g.grip, nil
	if bandage then
		k = os.clock() * 7
		R = V(0.35 + math.cos(k) * 0.35, -1.25, -0.85 + math.sin(k) * 0.35) L = V(-0.35, -1.2, -0.8)
	elseif po and po.left then L = G * po.left
	elseif two then L = G * (g.slot == 2 and g.grip + V(-0.18, -0.06, 0) or g.fore + V(0, g.kind == "melee" and 0 or -0.16, 0)) end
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
	local slide = g.rpm and o.cyc < 0.1 and g.style ~= "pump" and math.sin(o.cyc / 0.1 * math.pi) or 0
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
	function E.shot(m, id, from, dir, seed)
		if m == me.Character or not m then return end
		local g, o = Guns.By[id], Men.All[m]
		if not g then return end
		if o then o.cyc = 0 end
		local mz = o and muzzle(o) or CFrame.lookAt(from, from + dir)
		mz = CFrame.lookAt(mz.Position, mz.Position + dir)
		local skip = { Fx.home, cam, m }
		if g.kind == "throw" then Fx.shot({ pos = from, from = from, vel = dir * g.speed, g = g, skip = skip }) return end
		Fx.muzzle(mz, g, false)
		if g.kind == "launch" then Fx.backblast(mz, 4.6) end
		Gun.bullets(g, from, dir, seed, false, 0, skip, mz.Position)
		if g.shell then Fx.shell(g.shell, g.size, mz * CFrame.new(0, 0, 1.6), mz.RightVector * 8 + V(0, 5, 0)) end
	end
	function E.blood(part, at, dir, dmg)
		if not part or not part.Parent then return end
		if part:IsDescendantOf(me.Character or game) then if Gun.hurt then Gun.hurt(dmg, dir) end if not Gun.third then Fx.shake = math.max(Fx.shake or 0, 0.7) end end
		Fx.blood(part, part.CFrame:PointToWorldSpace(at), dir, dmg)
	end
	function E.ping(part, at, dir) if part and at then local q = Instance.new("Part") q.Material = Enum.Material.Metal Fx.impact(q, at, dir and -dir or V(0, 1, 0), dir or V(0, 0, 1), false) q:Destroy() end end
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
			if not r or not r.Parent or not h or h.Health <= 0 then continue end
			local d = (r.Position - c).Magnitude
			if d < 700 and (m ~= me.Character or Gun.third) then pose(o, dt, d < 160) end
			-- хромота
			local ll, rl = m:GetAttribute("w_lleg") == 1, m:GetAttribute("w_rleg") == 1
			local sp = (r.AssemblyLinearVelocity * V(1, 0, 1)).Magnitude
			if (ll or rl) and sp > 1 and o.J.rootj then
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
		if o then for _, d in o.m:GetDescendants() do if d:IsA("BasePart") and (d:FindFirstAncestor("Повязка") or d:FindFirstAncestor("Оружие")) then d.LocalTransparencyModifier = Gun.third and 0 or 1 end end end
	end)
end
return Men
