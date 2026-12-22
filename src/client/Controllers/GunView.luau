-- Оружие и руки в кадре от первого лица. Руки блочные, из Роблокса, но с пальцами, рукавом и манжетой (tools/guns/hands.py). Запускает Gun.luau.
local RS = game:GetService("ReplicatedStorage")
local me = game:GetService("Players").LocalPlayer
local Guns = require(RS.Shared.Guns)
local Anim = require(script.Parent.GunAnim)
local View = { gun = nil, parts = {}, muzzle = CFrame.new(), hidden = false }
local V, rad = Vector3.new, math.rad
local A, K = Anim.A, Anim.K
local cam = workspace.CurrentCamera
local art = nil
local home, arms, props
local UP, LOW = 1.06, 1.06 -- длина плеча и предплечья до запястья

local function ghost(p)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	return p
end
local function limb(name, size, color, mat)
	local p = Instance.new("Part")
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Name = name p.Size = size p.Color = color p.Material = mat or Enum.Material.SmoothPlastic
	return ghost(p)
end
-- детали рук: размер и сдвиг середины от начала координат кисти (середина рукояти или ось цевья)
local HAND = {
	handr = { V(0.348, 0.336, 0.605), V(-0.0025, 0.0107, -0.0312) }, fistr = { V(0.348, 0.325, 0.443), V(-0.0025, 0.0053, 0.05) },
	handl = { V(0.381, 0.364, 0.437), V(-0.0034, -0.1071, 0.0564) }, fistl = { V(0.348, 0.325, 0.443), V(0.0025, 0.0053, 0.05) },
	low = { V(0.357, 0.964, 0.357), V() }, up = { V(0.37, 1.071, 0.37), V() }, cuff = { V(0.279, 0.179, 0.279), V() },
}
local WR, WL, WF = V(0.043, -0.03, 0.25), V(-0.043, -0.2, 0.25), V(-0.043, -0.03, 0.25) -- запястья: правое, левое под цевьём, левый кулак
local function piece(name, color)
	local t = nil
	for _, m in { "hands", "sleeve" } do t = t or art and art:FindFirstChild(m) and art[m]:FindFirstChild(name) end
	local p = t and ghost(t:Clone()) or limb(name, HAND[name][1], color)
	p.Color = color
	local sa = p:FindFirstChildWhichIsA("SurfaceAppearance")
	if sa then sa.Color = color end
	return p
end
-- кожа как у персонажа; если он зелёный или синий, рука обычная
local function skinOf(ch)
	local hand = ch and ch:FindFirstChild("RightHand")
	local c = hand and hand.Color or Color3.fromRGB(234, 184, 146)
	local h, sat, v = c:ToHSV()
	if h > 0.13 and h < 0.97 or sat < 0.08 or sat > 0.8 or v < 0.16 then return Color3.fromRGB(236, 180, 142) end
	return c
end
View.look = { sleeve = Color3.fromRGB(84, 92, 66), cuff = Color3.fromRGB(226, 220, 208), pants = Color3.fromRGB(84, 88, 62), glove = nil, mat = Enum.Material.SmoothPlastic }
function View.dress(ch)
	if arms then arms.model:Destroy() end
	local m = Instance.new("Model") m.Name = "Руки"
	arms = { model = m }
	local L = View.look
	local skin = L.glove or skinOf(ch)
	arms.Right = { up = piece("up", L.sleeve), low = piece("low", L.sleeve), cuff = piece("cuff", L.cuff), hand = piece("handr", skin), fist = piece("fistr", skin) }
	arms.Left = { up = piece("up", L.sleeve), low = piece("low", L.sleeve), cuff = piece("cuff", L.cuff), hand = piece("handl", skin), fist = piece("fistl", skin) }
	for _, s in { "Left", "Right" } do for _, p in arms[s] do p.Parent = m end end
	arms.leg = { lleg = limb("LeftLowerLeg", V(0.62, 1.5, 0.62), L.pants, L.mat), rleg = limb("RightLowerLeg", V(0.62, 1.5, 0.62), L.pants, L.mat), larm = limb("LeftLowerArm", V(0.44, 1.3, 0.44), L.sleeve, L.mat), rarm = limb("RightLowerArm", V(0.44, 1.3, 0.44), L.sleeve, L.mat), body = limb("Torso", V(1.5, 1.2, 0.8), L.sleeve, L.mat) }
	arms.leg.head = arms.leg.body
	for _, p in arms.leg do p.Parent = m end
	m.Parent = home
end

local FAR = CFrame.new(0, -5000, 0)
-- одна полоса бинта: чуть шире руки или ноги, по очереди наклонена в разные стороны
function View.band()
	local p = ghost(Instance.new("Part"))
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Color, p.Material = Color3.fromRGB(226, 216, 192), Enum.Material.SmoothPlastic
	return p
end
-- i-я полоса из n на участке от y0 длиной len вдоль части размером s
function View.bandAt(s, i, n, y0, len)
	local h = len / n * 1.35
	return V(s.X + 0.07 + (i % 2) * 0.025, h, s.Z + 0.07 + (i % 2) * 0.025), CFrame.new(0, y0 + len * (i - 0.5) / n, 0) * A((i % 2 * 2 - 1) * 3.5, 0, (i % 2 * 2 - 1) * -4.5)
end
function View.init()
	art = RS:WaitForChild("GunArt", 10)
	home = Instance.new("Folder") home.Name = "В руках" home.Parent = cam
	props = { shell = art and ghost(art.casing.shell:Clone()), strip = ghost(Instance.new("Part")) }
	props.strip.Color = Color3.fromRGB(206, 194, 166) props.strip.Material = Enum.Material.SmoothPlastic props.strip.Size = V(0.2, 0.02, 0.4)
	for i = 1, 6 do props["band" .. i] = View.band() end
	for _, p in props do p.CFrame = FAR p.Parent = home end
	if props.shell then props.shell.Size = props.shell.Size * 0.85 end
	View.dress(me.Character)
	if art then task.spawn(function() game:GetService("ContentProvider"):PreloadAsync(art:GetDescendants()) end) end
	return art ~= nil
end

local st = { a = 0, bob = 0, move = 0, run = 0, eq = 0, wall = 0, swayX = 0, swayY = 0, vz = 0, z = 0, vr = 0, r = 0, vy = 0, y = 0, cyc = 9, roll = 0, limp = 0 }
View.st = st
function View.equip(id)
	for _, q in View.parts do q.p:Destroy() end
	View.parts = {} View.gun = nil
	local g = Guns.By[id]
	if not g or not art or not art:FindFirstChild(id) then return end
	for _, p in art[id]:GetChildren() do
		local c = ghost(p:Clone()) c.CFrame = FAR c.Parent = home
		View.parts[p.Name] = { p = c, at = p.CFrame }
	end
	View.gun = g
	st.eq = 0 st.cyc = 9 st.a = 0
	local at = g.at or (g.style == "box" and V(0.5, -0.74, -1.3)) or (g.id == "m82" and V(0.5, -0.7, -1.35)) or (g.slot == 2 and V(0.36, -0.52, -1.5) or V(0.44, -0.6, -1.02))
	View.hip = CFrame.new(at) * CFrame.Angles(0, rad(g.slot <= 3 and 1.5 or 0), 0) * CFrame.new(-g.grip)
	View.aimCf = g.aim and CFrame.lookAt(g.aim.eye, g.aim.to):Inverse() or View.hip
	View.turn = Anim.rest[id]
end
function View.fire(g)
	st.cyc = 0
	st.vz += g.kick.Z * 13 st.vr += g.kick.X * 5.2 st.vy += (math.random() - 0.5) * g.kick.Y * 9
end

local function reach(_, S, T, hint)
	local d = T - S
	local n = d.Unit
	local L = math.min(d.Magnitude, UP + LOW - 0.06)
	S = T - n * L -- далеко тянется: плечо подаётся вперёд, кисть всегда на месте
	local x = (UP * UP - LOW * LOW + L * L) / (2 * L)
	local h = math.sqrt(math.max(UP * UP - x * x, 0))
	local side = hint - n * hint:Dot(n)
	local E = S + n * x + side.Unit * h
	return E, T, S
end
local list, cfs = {}, {}
local function put(p, cf) table.insert(list, p) table.insert(cfs, cf) end
local function along(a, b, back) -- часть лежит от a к b, низ (-Y) смотрит в b
	local y = (a - b).Unit
	local x = y:Cross(back).Unit
	return CFrame.fromMatrix((a + b) / 2, x, y)
end
-- рука: S плечо, T центр того, что держит кисть, ax вдоль чего лежит рукоять, всё в системе камеры.
-- side 1: правая, кулак вокруг рукояти (ax смотрит вверх к большому пальцу); -1: левая, ладонь снизу (ax смотрит назад к себе). follow: насколько кисть слушается предплечья
local function arm(q, side, S, T, ax, back, follow, hint, C, fist)
	if not T then for _, p in q do put(p, FAR) end return end
	local E = reach(nil, S, T, hint)
	local d = (E - T).Unit
	local H
	if side == 1 or fist then
		local z = back:Lerp(d, follow) z = (z - ax * z:Dot(ax)).Unit
		H = CFrame.fromMatrix(T, ax:Cross(z), ax, z)
	else
		local y = (-back):Lerp(-d, follow) y = (y - ax * y:Dot(ax)).Unit
		H = CFrame.fromMatrix(T, y:Cross(ax), y, ax)
	end
	local W = H * (side == 1 and WR or fist and WF or WL)
	E, W, S = reach(nil, S, W, hint)
	local n = (E - W).Unit
	local zf = H.LookVector * -1
	zf = math.abs(zf:Dot(n)) > 0.9 and H.UpVector or zf
	put(q.up, C * along(S, E, zf) * CFrame.new(HAND.up[2]))
	put(q.low, C * along(W + n * 1.044, W + n * 0.08, zf))
	put(q.cuff, C * along(W + n * 0.14, W - n * 0.04, zf))
	local h = fist and q.fist or q.hand
	put(h, C * H * CFrame.new(HAND[(fist and "fist" or "hand") .. (side == 1 and "r" or "l")][2]))
	put(fist and q.hand or q.fist, FAR)
end

-- act: { kind, k, empty, next, limb }; возвращает точку дула в мире
function View.step(dt, C, o)
	local g = View.gun
	table.clear(list) table.clear(cfs)
	local act = o.act
	local s = math.min(dt, 0.05)
	-- пружины отдачи
	local calm = g and g.calm or 8
	for _ = 1, 2 do
		local h = s / 2
		st.vz += (-st.z * 260 - st.vz * 22) * h st.z += st.vz * h
		st.vr += (-st.r * 210 - st.vr * (12 + calm)) * h st.r += st.vr * h
		st.vy += (-st.y * 210 - st.vy * 18) * h st.y += st.vy * h
	end
	local f = function(sp) return 1 - math.exp(-sp * s) end
	local wantAim = (o.aim and not (act and act.kind ~= "equip")) and 1 or 0
	st.a += (wantAim - st.a) * f(g and g.aimT and 3.2 / g.aimT or 12)
	st.run += ((o.run and not act and 1 or 0) - st.run) * f(9)
	st.move += (math.min(o.speed / 14, 1.4) - st.move) * f(8)
	st.bob += s * (5.2 + o.speed * 0.34) * math.min(st.move, 1)
	st.wall += ((o.wall or 0) - st.wall) * f(10)
	st.swayX += (math.clamp(o.dx * -0.35, -5, 5) - st.swayX) * f(9)
	st.swayY += (math.clamp(o.dy * -0.35, -5, 5) - st.swayY) * f(9)
	st.eq = math.min(st.eq + s / 0.42, 1)
	st.cyc += s
	local P = nil
	if g and act then
		if act.kind == "reload" then local mg = View.parts.mag P = Anim.reload[g.style] and Anim.reload[g.style](act.k, g, mg and mg.at.Position or g.grip, act.empty)
		elseif act.kind == "throw" then P = Anim.throw(act.k, g, act.next)
		elseif act.kind == "hammer" or act.kind == "wrench" or act.kind == "mine" or act.kind == "medkit" then P = Anim[act.kind](act.k, g) end
	end
	P = P or {}
	local a = st.a * st.a * (3 - 2 * st.a)
	local calmK = 1 - a * 0.86
	local t = os.clock()
	local G
	if g then
		local base = View.hip:Lerp(View.aimCf, a)
		local e = 1 - (1 - st.eq) ^ 3
		local pre = CFrame.new(math.sin(st.bob) * 0.035 * st.move * calmK, (-math.abs(math.cos(st.bob)) * 0.04 + 0.02) * st.move * calmK + math.sin(t * 1.5) * 0.006 * calmK - (1 - e) * 1.3 - st.limp * 0.06, st.z + st.wall * 0.8)
			* A(st.r * calmK * 1.4 + st.r * 0.5 - (1 - e) * 40 + math.sin(t * 1.3) * 0.25 * calmK, st.y + st.swayX * calmK * 0.6, st.swayX * 0.9 * calmK + math.sin(st.bob) * 1.6 * st.move * calmK)
			* A(st.swayY * 0.5 * calmK + st.wall * 22, 0, 0)
		local pivot = View.hip * g.grip
		local run = CFrame.new(-0.12 * st.run, -0.1 * st.run + math.sin(st.bob * 2) * 0.03 * st.run, 0) * A(-16 * st.run, 38 * st.run, 12 * st.run)
		G = pre * Anim.around(pivot * (1 - a), run) * base
		if View.turn then G = G * Anim.around(g.grip, View.turn) end
		if P.gun then local grip = g.grip local cg = base.Rotation G = G * CFrame.new(grip) * cg:Inverse() * P.gun * cg * CFrame.new(-grip) end
		if o.shake and o.shake > 0 then G = G * CFrame.new((math.random() - 0.5) * 0.02 * o.shake, (math.random() - 0.5) * 0.02 * o.shake, 0) * A((math.random() - 0.5) * 0.8 * o.shake, 0, (math.random() - 0.5) * 0.8 * o.shake) end
	end
	local W = C
	local scoped = g and g.scope and a > 0.93
	View.scoped = scoped and g.scope or nil
	local wrapAct = act and act.kind == "bandage"
	if not g or scoped or View.hidden then
		for _, q in View.parts do put(q.p, FAR) end
		if arms then arm(arms.Left) arm(arms.Right) for _, p in arms.leg do put(p, FAR) end end
		for _, p in props do put(p, FAR) end
		workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		View.muzzle = C * CFrame.new(0.05, -0.12, -1.5) View.G = C * CFrame.new(0.3, -0.4, -1)
		return
	end
	-- ход затвора от выстрела
	local slide = P.slide or 0
	local fa = st.cyc
	if g.style == "pump" then
		if fa < 0.7 and not act then slide = K(fa, { 0.16, 0, 0.3, 1, 0.36, 1, 0.5, 0 }) end
	elseif g.slide and g.rpm then
		local T = math.min(60 / g.rpm * 0.85, 0.12)
		if fa < T then slide = math.max(slide, math.sin(fa / T * math.pi)) end
		if o.empty and not act and (g.style == "pistol" or g.style == "m4") then slide = 1 end
	end
	for name, q in View.parts do
		local cf = q.at
		if name == g.slide then cf = CFrame.new(0, 0, slide * g.back) * cf
		elseif name == "mag" then if P.noMag then cf = nil elseif P.mag then cf = P.mag * cf end
		elseif name == "trigger" then local z = q.p.Size.Y / 2 if fa < 0.1 or o.down then cf = cf * CFrame.new(0, z, 0) * A(14, 0, 0) * CFrame.new(0, -z, 0) end
		elseif name == "hammer" and g.kind == "gun" then cf = cf * A(fa < 0.05 and 40 or 0, 0, 0)
		elseif name == "ring" then if P.noRing then cf = nil elseif P.ring then cf = P.ring * cf end
		elseif name == "rocket" then if o.empty and not P.rocket or P.noRocket then cf = nil elseif P.rocket then cf = P.rocket * cf end
		elseif name == "chain" and o.down then cf = cf * CFrame.new(0, 0, (fa * 9 % 0.0678) - 0.034) end
		if P.hide or (wrapAct and act.k > 0.97) then cf = nil end
		put(q.p, cf and W * G * cf or FAR)
	end
	-- кисти: точка и ось того, что они держат
	local gun = g.kind == "gun" or g.kind == "launch"
	local up, bk, rt = G.UpVector, -G.LookVector, G.RightVector
	local R = G * (P.right or g.grip)
	local Rax, Rback, Rf = (up - bk * (g.tilt or 0.3)).Unit, bk, gun and 0.35 or 1
	local Lp = P.left or (g.slot == 2 and g.grip + V(-0.03, -0.04, -0.02)) or g.fore
	local Lc = Lp and G * Lp
	local Lax, Lback, Lf = bk, -up, 0.75
	if g.slot == 2 and not P.left then Lax, Lback, Lf = Rax, -rt, 0.3
	elseif P.left and P.left ~= g.fore then Lax, Lback, Lf = up, -rt, 1 end
	if g.style == "pump" and Lp == g.fore then Lc = G * (g.fore + V(0, 0, slide * g.back)) end
	if P.gun and not P.left and g.fore then Lc = G * g.fore end
	if g.kind == "melee" and g.fore then
		local h = (g.grip - g.fore) h = G:VectorToWorldSpace(h).Unit
		Rax, Rback, Rf, Lax, Lback, Lf = -h, bk, 1, h, -up, 1 Lc = G * g.fore
		if g.id == "hammer" then Lax, Lback = -h, bk end -- молот: обе кисти кулаком на рукояти
	end
	local stripCf, legCf, bands = FAR, {}, {}
	if wrapAct then
		-- перевязка: нога или рука перед глазами, рулон ходит вокруг неё кругами
		local k, limb = act.k, act.limb or "lleg"
		local p = arms.leg[limb] or arms.leg.lleg
		local isLeg = limb == "lleg" or limb == "rleg"
		local e = K(k, { 0, 1, 0.14, 0, 0.88, 0, 1, 1 })
		local base = isLeg and CFrame.new(limb == "lleg" and -0.12 or 0.12, -0.72 - e * 1.6, -1.75 + e * 0.3) * A(-62, 0, limb == "lleg" and 6 or -6)
			or (limb == "body" or limb == "head") and CFrame.new(0, -1.25 - e * 1.2, -1.5) * A(-20, 0, 0) or CFrame.new(0, -0.62 - e * 1.6, -1.35) * A(0, 0, limb == "larm" and -72 or 72)
		local n = K(k, { 0.18, 0, 0.78, 1 })
		local turn = n * 5.2 * math.pi * 2
		local rr = p.Size.X / 2 + 0.16
		local rz = p.Size.Z / 2 + 0.16
		local y0, len = -0.36, 0.72
		local y = y0 + len * n
		local pull = K(k, { 0.78, 0, 0.84, 1, 0.9, 0.4 })
		local at = V(math.cos(turn) * (rr + pull * 0.5), y, math.sin(turn) * (rz + pull * 0.2))
		legCf[p] = base
		if k > 0.18 and k < 0.96 then
			for i = 1, 6 do
				local part = math.clamp(n * 6 - i + 1, 0, 1)
				if part > 0 then local size, cf = View.bandAt(p.Size, i, 6, y0, len) props["band" .. i].Size = size * V(1, math.max(part, 0.3), 1) bands[i] = base * cf end
			end
			local edge = V(math.cos(turn - 0.9) * p.Size.X * 0.54, y, math.sin(turn - 0.9) * p.Size.Z * 0.54)
			local m = base * edge
			local to = base * at
			props.strip.Size = V(0.2, 0.015, (to - m).Magnitude)
			stripCf = CFrame.lookAt((m + to) / 2, to, base.LookVector)
		end
		local roll = View.parts.body
		if k > 0.12 and k < 0.92 then
			for i, pp in list do if pp == roll.p then cfs[i] = W * base * CFrame.new(at) * CFrame.Angles(0, -turn, 0) * A(0, 0, 90) * CFrame.new(-roll.at.Position) end end
			R = base * (at + V(math.cos(turn) * 0.12, 0, math.sin(turn) * 0.12)) Rax, Rback, Rf = base.UpVector, V(0, 0, 1), 1
		end
		Lc = base * V(-p.Size.X / 2 - 0.1 - pull * 0.35, y0 - 0.12, 0.1)
		Lax, Lback, Lf = V(0, 0, 1), V(0, -1, 0), 1
		if e > 0.6 then Lc = V(-0.5, -1.7, -0.9) end
	end
	for _, p in arms.leg do put(p, legCf[p] and W * legCf[p] or FAR) end
	for i = 1, 6 do put(props["band" .. i], bands[i] and W * bands[i] or FAR) end put(props.strip, stripCf ~= FAR and W * stripCf or FAR)
	put(props.shell, P.shell and W * G * CFrame.new(Lp + V(0.02, 0.1, -0.02)) or FAR)
	local rs, ls = V(0.62, -1.02, 0.12), V(-0.46, -1.06, 0.1)
	if g.slot == 2 then rs, ls = V(0.5, -1.0, -0.1), V(-0.42, -1.02, -0.1) end
	arm(arms.Right, 1, rs, R, Rax, Rback, Rf, V(0.8, -1, 0.1), W, not gun)
	arm(arms.Left, -1, ls, Lc, Lax, Lback, Lf, V(-0.75, -1, 0), W, g.id == "hammer")
	workspace:BulkMoveTo(list, cfs, Enum.BulkMoveMode.FireCFrameChanged)
	View.G = W * G
	View.muzzle = W * G * CFrame.new(g.mz or V(0, 0, -0.5))
end
return View
