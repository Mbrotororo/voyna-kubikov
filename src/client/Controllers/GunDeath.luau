-- Смерть бойца: тело не рассыпается, а падает на колени, вперёд, на спину или набок и лежит до возрождения. Свою смерть игрок видит
-- от третьего лица: камера отходит назад, мышью можно осмотреться. Погиб в технике: камера смотрит на горящую машину.
-- Сервер ставит бойцу атрибуты Die (вид падения 1..5) и DieWay (куда толкнуло), всё остальное считает каждый игрок у себя.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local me = game:GetService("Players").LocalPlayer
local cam = workspace.CurrentCamera
local C = script.Parent
local Gun = require(C.Gun) :: any
local Men = require(C.GunMen) :: any
local Fx = require(C.GunFx) :: any
local Ray = require(C.GunRay) :: any
local Ground = require(RS.Shared.Ground)
local Death = { order = 56, now = nil :: any }
local V, CF, A = Vector3.new, CFrame.new, CFrame.Angles
local UPV, G = V(0, 1, 0), 95 -- G: с какой быстротой падает тело с крыши

-- суставы: имя части и её сустава
local J = { waist = { "UpperTorso", "Waist" }, neck = { "Head", "Neck" }, rs = { "RightUpperArm", "RightShoulder" }, re = { "RightLowerArm", "RightElbow" }, rw = { "RightHand", "RightWrist" },
	ls = { "LeftUpperArm", "LeftShoulder" }, le = { "LeftLowerArm", "LeftElbow" }, lw = { "LeftHand", "LeftWrist" }, rh = { "RightUpperLeg", "RightHip" }, rk = { "RightLowerLeg", "RightKnee" }, ra = { "RightFoot", "RightAnkle" },
	lh = { "LeftUpperLeg", "LeftHip" }, lk = { "LeftLowerLeg", "LeftKnee" }, la = { "LeftFoot", "LeftAnkle" } }
local LINE = { "waist", "neck", "rs", "re", "rw", "ls", "le", "lw", "rh", "rk", "ra", "lh", "lk", "la" } -- от таза к кончикам
local function joint(m: Model, q: any): any
	local p = m:FindFirstChild(q[1]) local j = p and p:FindFirstChild(q[2]) :: any
	if not j then return nil end
	if j:IsA("Motor6D") and j.Part0 then return { j = j, a = j.Part0, b = p, c0 = j.C0, c1 = j.C1 } end
	if j:IsA("AnimationConstraint") and j.Attachment0 and j.Attachment1 then return { j = j, a = j.Attachment0.Parent, b = p, c0 = j.Attachment0.CFrame, c1 = j.Attachment1.CFrame } end
	return nil
end

-- Позы. p: таз над землёй (вправо, вверх, назад), r: наклон таза, остальное углы суставов. H от таза до бедра, L1 бедро, L2 голень, W половина ширины груди
local function poses(H: number, L1: number, L2: number, W: number): any
	local k = H + L1 + 0.42
	return {
		knees = { p = V(0, k, 0.1), r = V(-0.06, 0, 0), waist = V(-0.2, 0, 0), neck = V(-0.45, 0.1, 0), rh = V(0.1, 0, 0.1), lh = V(0.02, 0, -0.1), rk = V(-1.6, 0, 0), lk = V(-1.52, 0, 0), ra = V(-0.8, 0, 0), la = V(-0.8, 0, 0), rs = V(0.2, 0, 0.12), ls = V(0.1, 0, -0.12), re = V(0.35, 0, 0), le = V(0.3, 0, 0) },
		sway = { p = V(0, k - 0.12, 0.05), r = V(-0.14, 0.05, 0.05), waist = V(-0.42, 0.1, 0.06), neck = V(-0.7, 0.2, 0.1), rh = V(0.22, 0, 0.1), lh = V(0.12, 0, -0.1), rk = V(-1.66, 0, 0), lk = V(-1.6, 0, 0), ra = V(-0.8, 0, 0), la = V(-0.8, 0, 0), rs = V(0.45, 0, 0.1), ls = V(0.4, 0, -0.1), re = V(0.2, 0, 0), le = V(0.15, 0, 0) },
		sit = { p = V(0, H + 0.95, L1 * 0.62), r = V(-0.12, 0.06, 0.07), waist = V(-0.5, 0.05, 0.12), neck = V(-0.85, 0.15, 0.12), rh = V(1.28, 0, 0.16), lh = V(1.22, 0, -0.2), rk = V(-2.55, 0, 0), lk = V(-2.5, 0, 0), ra = V(-0.8, 0, 0), la = V(-0.8, 0, 0), rs = V(0.75, 0, 0.2), ls = V(0.7, 0, -0.12), re = V(0.2, 0, 0), le = V(0.3, 0, 0), rw = V(0.3, 0, 0), lw = V(0.3, 0, 0) },
		face = { p = V(0, 0.56, -(0.3 + L1 + H)), r = V(-math.pi / 2, 0, 0), waist = V(0.04, 0, 0.08), neck = V(0.08, 1.15, 0), rh = V(-0.02, 0, 0.16), lh = V(0.02, 0, -0.1), rk = V(-0.12, 0, 0), lk = V(-0.5, 0, 0), ra = V(-0.7, 0, 0), la = V(-0.6, 0, 0), rs = V(-0.08, 0, 2.35), ls = V(0.05, 0, -0.45), re = V(0.05, 0, 0.7), le = V(0.1, 0, -0.35) },
		stag = { p = V(0, H + (L1 + L2) * 0.93 + 0.3, 0.7), r = V(0.3, 0, 0.04), waist = V(0.28, 0.1, 0), neck = V(0.35, 0, 0), rh = V(0.5, 0, 0.1), lh = V(-0.1, 0, -0.1), rk = V(-0.7, 0, 0), lk = V(-0.3, 0, 0), rs = V(1.0, 0, 0.7), ls = V(0.9, 0, -0.8), re = V(0.7, 0, 0), le = V(0.6, 0, 0) },
		back = { p = V(0, 0.56, H + L1 + 0.6), r = V(math.pi / 2, 0, 0), waist = V(-0.02, 0, 0.06), neck = V(0.05, -0.75, 0), rh = V(0.75, 0, 0.12), lh = V(0.03, 0, -0.2), rk = V(-1.35, 0, 0), lk = V(-0.1, 0, 0), ra = V(-0.1, 0, 0), la = V(-0.35, 0, 0), rs = V(-0.04, 0, 1.15), ls = V(-0.05, 0, -0.6), re = V(0.2, 0, 0.5), le = V(0.15, 0, -0.5) },
		half = { p = V(0.3, k + 0.1, 0.2), r = V(-0.1, 0, -0.35), waist = V(-0.3, 0, -0.1), neck = V(-0.4, 0, -0.2), rh = V(0.3, 0, 0.1), lh = V(0.7, 0, -0.1), rk = V(-1.7, 0, 0), lk = V(-1.4, 0, 0), ra = V(-0.6, 0, 0), la = V(0.2, 0, 0), rs = V(0.7, 0, 0.3), ls = V(0.8, 0, 0.1), re = V(0.9, 0, 0), le = V(1.2, 0, 0) },
		side = { p = V(1.4, W + 0.06, 0), r = V(0, 0, -math.pi / 2), waist = V(-0.3, -0.1, 0), neck = V(-0.25, 0, -0.3), rh = V(0.55, 0, 0), lh = V(0.95, 0, 0.1), rk = V(-0.8, 0, 0), lk = V(-1.35, 0, 0), ra = V(-0.4, 0, 0), la = V(-0.4, 0, 0), rs = V(1.75, 0, 0), ls = V(0.9, 0, 0.35), re = V(0.3, 0, 0), le = V(0.8, 0, 0) },
	}
end
-- виды падения: { поза, к какой секунде, как идёт: "in" разгоняется, "s" плавно, сколько ещё отбросило }
local KINDS = {
	{ { "knees", 0.5, "in" }, { "sway", 1.25, "s" }, { "face", 1.8, "in" } },
	{ { "stag", 0.28, "s" }, { "back", 0.85, "in", 1 } },
	{ { "half", 0.42, "in" }, { "side", 0.95, "in" } },
	{ { "knees", 0.5, "in" }, { "sway", 1.2, "s" }, { "sit", 2.1, "s" } },
	{ { "face", 0.55, "in", -5 } },
	{ { "stag", 0.12, "s" }, { "back", 0.65, "in", 5 } },
}
local LIE = { face = true, back = true, side = true }

local dead: { [Model]: any } = {}
-- круги появления и вертолётные площадки нарисованы чуть выше земли: на них лежат, а не под ними
local pads: { any }? = nil
local function ground(p: Vector3): number
	local y = math.max(Ground.height(p.X, p.Z), Ray.top(p.X, p.Z, p.Y + 0.6, 40) or -1e9)
	if not pads then
		local home, l = workspace:FindFirstChild("База"), {}
		if home then for _, q in home:GetDescendants() do if q:IsA("Part") and q.Shape == Enum.PartType.Cylinder and q.Size.Y > 12 and math.abs(q.CFrame.RightVector.Y) > 0.9 then table.insert(l, { x = q.Position.X, z = q.Position.Z, r = q.Size.Y / 2, y = q.Position.Y + q.Size.X / 2 }) end end end
		if #l > 0 then pads = l end
	end
	for _, q in pads or {} do
		if q.y > y and q.y < y + 1.2 and (q.x - p.X) ^ 2 + (q.z - p.Z) ^ 2 < q.r * q.r then y = q.y end
	end
	return y
end
-- оружие выпадает из рук и ложится рядом плашмя
local function drop(o: any, m: Model, d: any)
	local g = o and o.gun
	if not g then return end
	o.gun = nil
	local parts, hand = {}, m:FindFirstChild("RightHand") :: BasePart
	for _, q in o.off do local p = q.p if p and p.Parent and p:IsA("BasePart") and q.w and q.w.Parent then table.insert(parts, { p = p, at = q.at, w = q.w }) p.LocalTransparencyModifier = 0 end end
	if #parts == 0 or not hand then return end
	local at = parts[1].p.CFrame * parts[1].at:Inverse()
	-- оружие остаётся в бойце и на своём креплении, меняется только сдвиг: если крепление снять, движок треть секунды не рисует всё тело
	-- модель смотрит стволом в -Z: ложится на бок
	local side = d.F * V(d.kind == 3 and -1.9 or 2.1, 0, d.kind == 2 and 0.4 or -1.6)
	local y, thick = ground(V(side.X, at.Position.Y, side.Z)), 0.16
	d.fall = { parts = parts, hand = hand, a = at, b = CF(side.X, y + thick, side.Z) * A(0, d.yaw + 0.9, 0) * A(0, 0, math.pi / 2), t = 0, T = math.clamp(math.sqrt(2 * math.max(at.Position.Y - y, 0.5) / G) * 1.6, 0.3, 3) }
end
local function die(m: Model)
	local LT, root = m:FindFirstChild("LowerTorso") :: BasePart, m:FindFirstChild("HumanoidRootPart") :: BasePart
	local kind = m:GetAttribute("Die")
	if dead[m] or not kind or not LT or not root or not m:IsDescendantOf(workspace) then return end
	root.Anchored = true
	local js = {}
	for k, q in J do js[k] = joint(m, q) end
	local len = function(a, b) return a and b and math.abs(a.c1.Y) + math.abs(b.c0.Y) or 0.9 end
	local H = js.rh and math.abs(js.rh.c0.Y) or 0.2
	local ut = m:FindFirstChild("UpperTorso") :: BasePart
	local P = poses(H, len(js.rh, js.rk), len(js.rk, js.ra), ut and ut.Size.X / 2 or 1)
	local look = root.CFrame.LookVector * V(1, 0, 1)
	look = look.Magnitude > 0.01 and look.Unit or V(0, 0, -1)
	local list = KINDS[kind] or KINDS[1]
	local last = list[#list]
	local F = CFrame.lookAt(V(root.Position.X, 0, root.Position.Z), V(root.Position.X, 0, root.Position.Z) + look)
	local far = P[last[1]].p + V(0, 0, last[4] or 0)
	-- за спиной стена: тело сползает у неё, а не проходит насквозь
	local way = F:VectorToWorldSpace(far * V(1, 0, 1))
	if way.Magnitude > 0.5 then local r = Ray.hit(root.Position, way.Unit * (way.Magnitude + 2.6)) if r then local k = math.clamp((r.Distance - 2.6) / way.Magnitude, -0.3, 1) far = V(far.X * k, far.Y, far.Z * k) end end
	local y0 = root.Position.Y - 3
	local end_ = F * (far * V(1, 0, 1))
	local gA, gB = ground(V(root.Position.X, y0 + 1, root.Position.Z)), ground(V(end_.X, y0 + 1.4, end_.Z))
	local n = Ground.normal(end_.X, end_.Z)
	if gB > Ground.height(end_.X, end_.Z) + 0.2 then n = UPV end -- лежит на полу, а не на склоне
	local d = { m = m, js = js, LT = LT, root = root, last = {}, P = P, list = list, far = far, F = F, kind = kind, yaw = select(2, F:ToOrientation()), y0 = math.max(y0, gA - 1), gA = gA, gB = gB, n = n, t = 0, T = last[2], T0 = {}, blood = {}, mine = m == me.Character }
	d.L0 = F:Inverse() * (LT.CFrame - V(0, d.y0, 0))
	-- суставы пружинные: снимаем их и дальше ведём каждую часть тела сами, начиная с той позы, в которой застала смерть
	for k, q in js do d.T0[k] = q.c0:Inverse() * q.a.CFrame:Inverse() * q.b.CFrame * q.c1 end
	for _, q in m:GetChildren() do if q:IsA("BasePart") then q.Anchored = true q.CanCollide = false end end
	for _, q in js do if q.j:IsA("Motor6D") then q.j.Enabled = false end end
	drop(Men.All[m], m, d)
	dead[m] = d
	m.AncestryChanged:Connect(function() if not m:IsDescendantOf(workspace) and dead[m] == d then dead[m] = nil end end)
	return d
end
local EASE = { ["in"] = function(k) return k * k end, s = function(k) return k * k * (3 - 2 * k) end }
local function eul(v: Vector3?): CFrame return v and A(v.X, v.Y, v.Z) or CFrame.identity end
local function step(d: any, dt: number)
	d.t += dt
	local t = d.t
	if t > d.T + 5 and not d.air then return end -- улёгся
	-- какой отрезок идёт
	local a, b, k = nil, d.list[1], 1
	for i, q in d.list do
		local t0 = i > 1 and d.list[i - 1][2] or 0
		a, b = d.list[i - 1], q
		if t < q[2] or i == #d.list then k = math.clamp((t - t0) / (q[2] - t0), 0, 1) break end
	end
	local e = EASE[b[3]](k)
	local pa, pb = a and d.P[a[1]], d.P[b[1]]
	local lastOne = b == d.list[#d.list]
	local A0 = pa and CF(pa.p) * eul(pa.r) or d.L0
	local pbp = lastOne and d.far or pb.p
	local B0 = CF(pbp) * eul(pb.r)
	local L = A0:Lerp(B0, e)
	if lastOne and b[4] and math.abs(b[4]) > 2 then L += V(0, math.sin(k * math.pi) * 1.7, 0) end -- отбросило взрывом: летит дугой
	if lastOne and k >= 1 and LIE[b[1]] then local q = (t - b[2]) / 0.22 if q < 1 then L += V(0, math.sin(q * math.pi) * 0.13, 0) end end -- тело чуть подпрыгнуло
	local lie = LIE[b[1]] and e or 0
	local gA = d.gA > d.y0 and d.y0 + (d.gA - d.y0) * math.min(t / 0.35, 1) or d.gA
	local base = math.max(gA + (d.gB - gA) * math.min(lie * 1.5, 1), d.y0 - G * 0.5 * t * t)
	d.air = base > math.max(d.gA, d.gB) + 0.3
	local world = d.F * L + V(0, base, 0)
	if lie > 0 and d.n.Y < 0.9995 then -- ложится по склону
		local ax = UPV:Cross(d.n)
		world = CF(world.Position) * CFrame.fromAxisAngle(ax.Unit, math.asin(math.clamp(ax.Magnitude, 0, 0.7)) * lie) * world.Rotation
	end
	d.LT.CFrame = world
	d.last[d.LT] = world
	for _, n in LINE do
		local q = d.js[n]
		if q then
			local x = pa and eul(pa[n]) or d.T0[n]
			local c = (d.last[q.a] or q.a.CFrame) * q.c0 * x:Lerp(eul(pb[n]), math.min(e * 1.15, 1)) * q.c1:Inverse()
			d.last[q.b] = c q.b.CFrame = c
		end
	end
	-- кровь: сначала капли, потом лужа под телом
	if not d.air and not d.power then
		for i, w in { 0.35, 0.9, 1.5, 2.1, 2.8, 3.6 } do
			if t > d.T * 0.55 + w and not d.blood[i] then d.blood[i] = true Fx.stain(world.Position + V((math.random() - 0.5) * 1.3, 0.6, (math.random() - 0.5) * 1.3), V(0, -4, 0), 0.9 + i * 0.42) end
		end
	end
	local f = d.fall
	if f then
		f.t = math.min(f.t + dt, f.T)
		local q = f.t / f.T
		local c = f.a:Lerp(f.b, q) c = c.Rotation + V(c.X, f.a.Y + (f.b.Y - f.a.Y) * q * q, c.Z)
		c = (d.last[f.hand] or f.hand.CFrame):Inverse() * c
		for _, p in f.parts do p.w.C0 = c * p.at * p.w.C1 end
	end
end

-- ---------- своя смерть: камера ----------
local tone: ColorCorrectionEffect
local rode: any = nil -- в какой машине сидел только что
local function finish()
	local s = Death.now
	if not s then return end
	Death.now = nil
	tone.Enabled = false
	UIS.MouseBehavior = Enum.MouseBehavior.Default
	cam.CameraType = Enum.CameraType.Custom cam.FieldOfView = 70
	Gun.setThird(false)
end
local function begin(m: Model, d: any)
	Gun.setThird(true)
	local _, yaw = cam.CFrame:ToOrientation()
	local s = { m = m, d = d, t = 0, yaw = yaw, pitch = -0.32, from = cam.CFrame, fov = cam.FieldOfView, far = 0 }
	if rode and os.clock() - rode.t < 1.2 then
		s.car = rode.m
		if rode.cam then s.from = rode.cam s.yaw = select(2, rode.cam:ToOrientation()) end -- отходим от того вида, что был в машине
	end
	Death.now = s
	tone.Enabled = true tone.Saturation = 0 tone.Contrast = 0
end
local function look(dt: number)
	local s = Death.now
	if not s then if rode and rode.t == math.huge then rode.cam = cam.CFrame end return end
	if not s.m.Parent or me.Character ~= s.m then finish() return end
	s.t += dt
	-- штатная камера прячет своё тело, как в виде из глаз: показываем его каждый кадр
	if not s.list or s.t > s.nextList then
		s.list, s.nextList = {}, s.t + 0.5
		for _, x in s.m:GetDescendants() do if x:IsA("BasePart") or x:IsA("Decal") then table.insert(s.list, x) end end
	end
	for _, x in s.list do if x.LocalTransparencyModifier ~= 0 then x.LocalTransparencyModifier = 0 end end
	local k = math.clamp(s.t / 0.9, 0, 1) k = k * k * (3 - 2 * k)
	UIS.MouseBehavior = Enum.MouseBehavior.LockCenter
	local dm = UIS:GetMouseDelta()
	s.yaw -= dm.X * 0.004 + dt * 0.07
	s.pitch = math.clamp(s.pitch - dm.Y * 0.004, -1.25, 0.15)
	-- на что смотрим: своё тело, а если сгорел в технике, то сама машина
	local car = s.car
	local spot, dist
	if car and car.cf then
		spot, dist = car.cf.Position + V(0, 3, 0), math.max(car.c and car.c.len or 26, 20) * 1.35
	else
		local b = s.m:FindFirstChild("UpperTorso") or s.m:FindFirstChild("HumanoidRootPart")
		if not b then return end
		spot, dist = b.Position + V(0, 0.5, 0), 9.5
	end
	s.spot = s.spot and s.spot:Lerp(spot, math.min(dt * 9, 1)) or spot
	local way = -(CFrame.fromOrientation(s.pitch, s.yaw, 0).LookVector)
	local r = Ray.hit(s.spot, way * (dist + 1))
	local free = r and math.max(r.Distance - 1, 1.5) or dist
	s.far = s.far == 0 and math.min(free, 2) or s.far + (free - s.far) * math.min(dt * (free < s.far and 20 or 4), 1)
	local at = s.spot + way * s.far
	at = V(at.X, math.max(at.Y, Ground.height(at.X, at.Z) + 0.8), at.Z)
	local to = CFrame.lookAt(at, s.spot)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = s.from:Lerp(to, k)
	cam.Focus = CF(s.spot)
	cam.FieldOfView = s.fov + (58 - s.fov) * k
	tone.Saturation = -0.45 * k tone.Contrast = 0.12 * k
end

function Death.start()
	tone = Instance.new("ColorCorrectionEffect") tone.Name = "Смерть" tone.Enabled = false tone.Parent = cam
	local MW = require(C.MachineWorld) :: any
	local CS = game:GetService("CollectionService")
	local function join(m: Instance)
		if not m:IsA("Model") then return end
		local function go()
			if not m:GetAttribute("Die") then return end
			local d = die(m)
			if d and m == me.Character then begin(m, d) end
		end
		m:GetAttributeChangedSignal("Die"):Connect(go)
		m:GetAttributeChangedSignal("In"):Connect(function()
			if m ~= me.Character then return end
			local id = m:GetAttribute("In")
			if id then rode = { m = MW.All[id], t = math.huge } elseif rode then rode.t = os.clock() end
			if rode and not rode.m then rode = nil end
		end)
		go()
	end
	CS:GetInstanceAddedSignal("Man"):Connect(join)
	for _, m in CS:GetTagged("Man") do task.spawn(join, m) end
	me.CharacterAdded:Connect(finish)
	Run.PreSimulation:Connect(function(dt)
		local c = cam.CFrame.Position
		for _, d in dead do if d.mine or (d.root.Position - c).Magnitude < 900 then step(d, dt) end end
	end)
	Run:BindToRenderStep("смерть", Enum.RenderPriority.Camera.Value + 3, look)
end
return Death
