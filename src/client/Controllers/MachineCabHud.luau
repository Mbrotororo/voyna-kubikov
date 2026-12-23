-- Зелёный прицел лётчика на чистом экране. Вертолёт: перекрестие, курс, список оружия, дальность, рамка пушки, радар (вид глазами лётчика и прицел на ПКМ).
-- Самолёт: лесенка горизонта на носу, вектор полёта, шкалы скорости и высоты, курс, оружие, захват, радар.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Air = require(RS.Shared.Air)
local Cat = require(RS.Shared.Catalog)
local Ground = require(RS.Shared.Ground)
local Ui = require(script.Parent.Ui)
local Keys = require(script.Parent.UiKeys)
local D = require(script.Parent.MachineDrive)
local F = require(script.Parent.MachineFly)
local MW = require(script.Parent.MachineWorld)
local Ray = require(script.Parent.GunRay)
local Cab = require(script.Parent.MachineCab)
local Compass = require(script.Parent.MachineCompass)
local Heat = require(script.Parent.MachineHeat)
local Set = require(script.Parent.MenuSet)
local Hud = { order = 63 }
local C3, V2, U = Color3.fromRGB, Vector2.new, UDim2.fromOffset
local G, RED, AMB, INK = C3(98, 255, 122), C3(255, 74, 58), C3(255, 196, 64), C3(4, 20, 8)
local MONO = Font.new("rbxasset://fonts/families/RobotoMono.json", Enum.FontWeight.Medium)
local BOLD = Font.new("rbxasset://fonts/families/RobotoMono.json", Enum.FontWeight.Bold)
local MID = V2(0.5, 0.5)
local cam = workspace.CurrentCamera
local M = 3.57
local rad, deg, abs, floor, clamp = math.rad, math.deg, math.abs, math.floor, math.clamp
local LETTER = { [0] = "С", [90] = "В", [180] = "Ю", [270] = "З" }

-- ---------- кисти: всё от середины родителя ----------
local function ln(p, x, y, w, h, a, col)
	return Ui.new("Frame", p, { AnchorPoint = MID, Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), Rotation = a or 0, BackgroundColor3 = col or G, BorderSizePixel = 0 })
end
local function tx(p, s, x, y, size, al, col, bold) -- al: -1 от точки вправо, 0 по середине, 1 до точки
	local t = Ui.new("TextLabel", p, { AnchorPoint = V2(al == -1 and 0 or al == 1 and 1 or 0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, y), Size = U(0, size), AutomaticSize = Enum.AutomaticSize.X, BackgroundTransparency = 1, FontFace = bold and BOLD or MONO, TextSize = size, Text = s, TextColor3 = col or G })
	Ui.new("UIStroke", t, { Color = INK, Thickness = 1, Transparency = 0.45 })
	return t
end
local function ring(p, x, y, r, th, col)
	local f = Ui.new("Frame", p, { AnchorPoint = MID, Position = UDim2.new(0.5, x, 0.5, y), Size = U(r * 2, r * 2), BackgroundTransparency = 1 })
	Ui.new("UICorner", f, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", f, { Thickness = th, Color = col or G })
	return f
end
local function node(p, x, y, w, h, clip) return Ui.new("Frame", p, { AnchorPoint = MID, Position = UDim2.new(0.5, x or 0, 0.5, y or 0), Size = U(w or 0, h or 0), BackgroundTransparency = 1, ClipsDescendants = clip == true }) end
-- отрезок между двумя точками экрана
local function seg(f, a, b, th) local d = b - a f.Position = U((a.X + b.X) / 2, (a.Y + b.Y) / 2) f.Size = U(d.Magnitude, th or 2) f.Rotation = deg(math.atan2(d.Y, d.X)) end
-- лента с делениями, едет под неподвижной меткой. word(v) подпись деления или nil
local function tape(p, x, y, w, h, up, step, px, size, word, side)
	local b = node(p, x, y, w, h, true)
	local n = math.ceil((up and h or w) / (step * px)) + 2
	local l = {}
	for i = 1, n do l[i] = { ln(b, 0, 0, 2, 2), tx(b, "", 0, 0, size, up and -(side or 1) or 0) } end
	return function(v)
		local base = floor(v / step + 0.5)
		for i, q in l do
			local k = base + i - 1 - floor(n / 2)
			local at = (k * step - v) * px
			local s = word(k * step)
			if up then
				local e = (side or 1) * w / 2
				q[1].Size = U(s and 14 or 8, 2) q[1].Position = UDim2.new(0.5, e - (side or 1) * (s and 7 or 4), 0.5, -at)
				q[2].Position = UDim2.new(0.5, e - (side or 1) * 20, 0.5, -at) q[2].AnchorPoint = V2((side or 1) == 1 and 1 or 0, 0.5)
			else
				q[1].Size = U(2, s and 16 or 9) q[1].Position = UDim2.new(0.5, at, 0.5, h / 2 - (s and 8 or 4.5))
				q[2].Position = UDim2.new(0.5, at, 0.5, -h / 2 + size * 0.6)
			end
			q[2].Text = s or ""
		end
	end, b
end
local function course(v) v = floor(v + 0.5) % 360 return LETTER[v] or string.format("%03d", v) end
local function corners(p, w, h, k) for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do ln(p, sx * (w / 2 - k / 2), sy * h / 2, k, 2) ln(p, sx * w / 2, sy * (h / 2 - k / 2), 2, k) end end end

-- всё для шкал одним махом
local function facts(m)
	local s = F.mac == m and F.st or nil
	local vel = m.vel or m.cf.LookVector * (m.v or 0)
	local l = cam.CFrame.LookVector
	local from = cam.CFrame.Position
	local w = m.c.guns[F.mac == m and F.weapon or 1]
	return {
		s = s, vel = vel, kmh = vel.Magnitude * Air.KMH, alt = math.max(m.cf.Y - Ground.height(m.cf.X, m.cf.Z), 0) / M, climb = vel.Y * Air.KMH / 3.6,
		head = deg(math.atan2(l.X, -l.Z)) % 360, nose = deg(math.atan2(m.cf.LookVector.X, -m.cf.LookVector.Z)) % 360, thr = s and (m.c.kind == "plane" and s.thr or s.spin) or 1,
		far = D.aim and not F.sky and (D.aim - from).Magnitude / M or nil, gun = w, sh = w and w.shells[1], g = F.weapon,
	}
end
local function arms(m) -- список оружия: { клавиша, имя, осталось, выбрано }
	local r = {}
	local p = D.group()
	if (m.c.guns[1].ammo[1] or 0) > 0 then table.insert(r, { Keys.label(p .. "fire"), m.c.guns[1].name:gsub("^[%d,]+ мм ", ""), m.ammo[1][1] or 0, D.hold == "main" }) end
	if D.seat == 1 then for k, g in F.list(m) do table.insert(r, { Keys.label(p .. k), m.c.guns[g].name, m.ammo[g][1] or 0, g == F.weapon }) end end
	return r
end
local function reach(m, g) local sh = g and g.shells[1] return sh and (sh.max and sh.max or sh.reach and sh.reach / M) or 1500 end

function Hud.start()
	local gui = Ui.gui("Прицел лётчика", 5)
	-- ==================== вертолёт ====================
	local heli = node(gui) heli.Position = UDim2.fromScale(0.5, 0.5) Ui.fit(heli)
	-- перекрестие: длинные усы, квадратик в середине, уголки
	for _, s in { -1, 1 } do ln(heli, s * 48, 0, 62, 2) ln(heli, 0, s * 42, 2, 50) ln(heli, s * 150, 0, 66, 2) for _, z in { -1, 1 } do ln(heli, s * 58, z * 28, 24, 2, s * z * 34) end ln(heli, s * 12, 0, 2, 9) ln(heli, 0, s * 12, 9, 2) end
	ln(heli, 0, -150, 2, 82) ln(heli, 0, 122, 2, 26) -- вниз короче: там поле пушки, а под ним иконки оружия
	local dot = node(heli, 0, 0, 5, 5) Ui.new("UIStroke", dot, { Thickness = 1.5, Color = G })
	local far = tx(heli, "", 0, 80, 19, 0)
	local hCourse = tape(heli, 0, -276, 300, 46, false, 2.5, 11, 17, function(v) return v % 5 == 0 and course(v) or nil end)
	for _, s in { -1, 1 } do ln(heli, s * 4, -246, 12, 2, s * 50) end
	-- справа: скорость подъёма, высота
	for i = -8, 8 do ln(heli, 272 - (i % 4 == 0 and 8 or 0), i * 15, i % 4 == 0 and 32 or 14, 2) end
	local up = node(heli, 300, 0) for _, s in { -1, 1 } do ln(up, 0, s * 4, 20, 2, s * 24) end ln(up, 9, 0, 2, 17)
	local upT = tx(up, "", 24, 0, 18, -1)
	local altT = tx(heli, "", 244, 0, 19, 1)
	-- слева: газ, скорость и список оружия
	local rows = {}
	for i = 1, 9 do rows[i] = { tx(heli, "", -348, 8 + i * 23, 17, -1), tx(heli, "", -332, 8 + i * 23, 17, -1), tx(heli, "", -186, 8 + i * 23, 17, 1) } end
	local spdT = tx(heli, "", -192, 0, 19, 1)
	-- снизу: куда повёрнута пушка внутри своих пределов, шкала дальности
	local turret = node(heli, 0, 202, 210, 104) corners(turret, 210, 104, 42)
	local tm = node(turret) for _, s in { -1, 1 } do ln(tm, s * 5, 0, 2, 20) ln(tm, 0, s * 10, 12, 2) end ln(tm, 0, 15, 2, 10)
	local rangeBar = node(heli, 158, 202) ln(rangeBar, 0, 0, 2, 104) for _, s in { -1, 1 } do ln(rangeBar, 6, s * 52, 12, 2) end
	local maxMark, farMark = node(rangeBar), node(rangeBar) ln(maxMark, 8, 0, 16, 2) ln(farMark, 11, 0, 22, 4)
	local maxT = tx(maxMark, "", 22, 0, 17, -1)
	-- предел пушки в мире: большая рамка
	local lim = {} for i = 1, 4 do lim[i] = Ui.new("Frame", gui, { AnchorPoint = MID, BackgroundColor3 = G, BackgroundTransparency = 0.25, BorderSizePixel = 0, Visible = false }) end
	local noseM = Ui.new("Frame", gui, { AnchorPoint = MID, Size = U(1, 1), BackgroundTransparency = 1 }) Ui.fit(noseM) for _, a in { 45, -45 } do for _, s in { -1, 1 } do ln(noseM, s * 6, (a > 0 and -1 or 1) * s * -6, 17, 2, a) end end
	-- радар слева сверху
	local rdr = Ui.new("Frame", gui, { Position = U(0, 0), Size = U(1, 1), BackgroundTransparency = 1 }) Ui.fit(rdr)
	local scr = Ui.new("Frame", rdr, { Position = U(66, 66), Size = U(208, 208), BackgroundColor3 = C3(14, 74, 34), BackgroundTransparency = 0.42, BorderSizePixel = 0, ClipsDescendants = true })
	for i = -2, 2 do ln(scr, i * 41.6, 0, i == 0 and 2 or 1, 208) end for i = -1, 1 do ln(scr, 0, i * 52, 208, 1) end
	local fan = { ln(scr, 0, 0, 2, 208), ln(scr, 0, 0, 2, 208) }
	local beam = ln(scr, 0, 0, 5, 208) beam.BackgroundTransparency = 0.6
	tx(rdr, "Радар", 170, 50, 17, 0) tx(rdr, "-90°", 66, 286, 14, -1) tx(rdr, "90°", 274, 286, 14, 1) tx(rdr, "1200 м", 60, 74, 14, 1) tx(rdr, "0", 60, 266, 14, 1)
	local blips = {}

	-- ==================== самолёт ====================
	-- то, что держится за нос: крестик носа, лесенка тангажа, дуга крена
	local DEG = 14 -- пикселей на градус при масштабе 1
	local jet = Ui.new("Frame", gui, { AnchorPoint = MID, Size = U(0, 0), BackgroundTransparency = 1 })
	local js = Ui.new("UIScale", jet, {})
	for _, s in { -1, 1 } do ln(jet, s * 17, 0, 20, 3) end ln(jet, 0, -14, 3, 16)
	local rung = {}
	for p = -90, 90, 5 do
		local h = node(jet)
		if p == 0 then for _, s in { -1, 1 } do ln(h, s * 150, 0, 190, 3) end
		else
			for _, s in { -1, 1 } do
				if p > 0 then ln(h, s * 95, 0, 70, 3) else for i = 0, 2 do ln(h, s * (68 + i * 26), 0, 16, 3) end end
				ln(h, s * 130, p > 0 and 6 or -6, 3, 12)
				if p % 10 == 0 then tx(h, tostring(abs(p)), s * 154, 0, 22, 0) end
			end
		end
		rung[p] = h
	end
	local arc = node(jet, 0, 20)
	for _, a in { -60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60 } do local z = rad(a) ln(arc, math.sin(z) * 236, math.cos(z) * 236, 3, a % 30 == 0 and 18 or 10, -a) end
	local bank = node(arc) for _, s in { -1, 1 } do ln(bank, s * 6, 0, 17, 3, s * 60) end
	-- то, что стоит на экране: курс, скорость, высота, списки
	local fix = node(gui) fix.Position = UDim2.fromScale(0.5, 0.5) Ui.fit(fix)
	local jCourse = tape(fix, 0, -262, 380, 46, false, 2.5, 11, 17, function(v) return v % 5 == 0 and course(v) or nil end)
	for _, s in { -1, 1 } do ln(fix, s * 4, -232, 12, 2, s * 50) end
	local jSpd = tape(fix, -330, 0, 84, 270, true, 20, 1.2, 17, function(v) return v >= 0 and v % 100 == 0 and tostring(v) or nil end, 1)
	local jAlt = tape(fix, 330, 0, 84, 270, true, 20, 1.2, 17, function(v) return v >= 0 and v % 100 == 0 and tostring(v) or nil end, -1)
	local function digits(x) local f = ln(fix, x, 0, 86, 32, 0, C3(5, 26, 11)) f.BackgroundTransparency = 0.15 f.ZIndex = 5 Ui.new("UIStroke", f, { Thickness = 2, Color = G }) local t = tx(f, "", 0, 0, 24, 0, G, true) t.ZIndex = 6 return t end
	local jv, ja = digits(-342), digits(342)
	tx(fix, "км/ч", -342, -152, 17, 0) tx(fix, "м", 342, -152, 17, 0)
	local mach, over, thr = tx(fix, "", -385, 158, 18, -1), tx(fix, "", -385, 181, 18, -1), tx(fix, "", -385, 204, 18, -1)
	local w1, w2, w3 = tx(fix, "", 385, 158, 18, 1), tx(fix, "", 385, 181, 18, 1), tx(fix, "", 385, 204, 18, 1)
	-- вектор полёта и линия падения бомб живут на весь экран
	local fpv = Ui.new("Frame", gui, { AnchorPoint = MID, Size = U(1, 1), BackgroundTransparency = 1 }) Ui.fit(fpv)
	ring(fpv, 0, 0, 8, 2) for _, s in { -1, 1 } do ln(fpv, s * 17, 0, 15, 2) end ln(fpv, 0, -14, 2, 10)
	local fall = Ui.new("Frame", gui, { AnchorPoint = MID, BackgroundColor3 = G, BorderSizePixel = 0, Visible = false })
	-- захват: шкала дальности ракеты и слово
	local lockBar = node(fix, 236, 0) ln(lockBar, 0, 0, 2, 190) for _, s in { -1, 1 } do ln(lockBar, -5, s * 95, 12, 2) end
	local lockM = node(lockBar) for _, s in { -1, 1 } do ln(lockM, 8, s * 3.5, 16, 2, s * -26) end local lockT = tx(lockM, "", -12, 0, 17, 1)
	local shoot = tx(fix, "ПУСК", 0, 138, 30, 0, G, true)
	local pull = tx(fix, "ВЫВОДИ", 0, -110, 36, 0, RED, true)

	-- ==================== схема повреждений без плашки, слева внизу ====================
	local MHud = require(script.Parent.MachineHud)
	local nest = Ui.dock(gui, 0, 1, 18, -18, 240, 191)
	-- что за техника: род и модель над схемой
	local cls, model = Ui.text(nest, "", 0, -50, 240, 20, { max = 17, color = G, z = 2 }), Ui.text(nest, "", 0, -31, 240, 26, { max = 24, heavy = true, z = 2 })
	local named = nil
	local home = nil
	local function scheme(mine: boolean)
		local z = MHud.field
		if not z or (home ~= nil) == mine then return end
		if mine then home = { z.Parent, z.Position } z.Parent = nest z.Position = U(0, 0)
		else z.Parent = home[1] z.Position = home[2] home = nil end
	end
	local function put(f, p) local v, on = cam:WorldToViewportPoint(p) f.Position = U(v.X, v.Y) return on, V2(v.X, v.Y) end
	local acc, turn = 0, 0
	local function drawHeli(m, q, sight)
		local c = m.c
		hCourse(q.head)
		far.Text = q.far and q.far < 5000 and floor(q.far + 0.5) .. " м" or "----"
		local top = reach(m, q.gun)
		far.TextColor3 = q.far and q.far > top and AMB or G
		local v = clamp(q.climb, -20, 20)
		up.Position = UDim2.new(0.5, 300, 0.5, -v * 6)
		upT.Text = string.format("%.1f м/с", q.climb)
		altT.Text = floor(q.alt + 0.5) .. " м" spdT.Text = floor(q.kmh + 0.5) .. " км/ч"
		altT.TextColor3 = q.alt < 8 and q.climb < -6 and RED or G
		turret.Visible = (c.guns[1].ammo[1] or 0) > 0 and D.hold == "main"
		local A = rad(c.arc or 60)
		tm.Position = UDim2.new(0.5, clamp(-m.yaw / A, -1, 1) * 96, 0.5, (0.5 - clamp((deg(m.pitch) - c.lo) / (c.hi - c.lo), 0, 1)) * 74)
		maxMark.Position = UDim2.new(0.5, 0, 0.5, -38) maxT.Text = floor(top + 0.5) .. " м"
		farMark.Position = UDim2.new(0.5, 0, 0.5, 52 - clamp((q.far or 1e4) / top, 0, 1.15) * 90)
		-- рамка пределов пушки
		local mz = m.cf * CFrame.new(m.spec.muzzle * m.spec.cell)
		local pts, ok = {}, turret.Visible
		for i, z in { { A, c.hi }, { -A, c.hi }, { -A, c.lo }, { A, c.lo } } do
			local d = (m.cf.Rotation * CFrame.fromOrientation(rad(z[2]), z[1], 0)).LookVector
			local s, on = cam:WorldToViewportPoint(cam.CFrame.Position + d * 900)
			if s.Z <= 1 then ok = false end
			pts[i] = V2(s.X, s.Y)
		end
		for i, l in lim do l.Visible = ok if ok then seg(l, pts[i], pts[i % 4 + 1], 1.5) end end
		noseM.Visible = put(noseM, cam.CFrame.Position + m.cf.LookVector * 900)
	end
	local function listHeli(m, q)
		local l = {}
		table.insert(l, { "", "Тяга", floor((q.s and q.s.spin or 1) * 100) .. " %", G })
		for _, a in arms(m) do table.insert(l, { a[4] and ">" or "", a[1] .. " " .. a[2], tostring(a[3]), a[3] <= 0 and RED or G }) end
		table.insert(l, { "", Keys.label("h_flare") .. " Ловушки", tostring(m.fl or 0), (m.fl or 0) <= 0 and RED or G })
		table.insert(l, { "", Keys.label("h_heat") .. " Тепло", Heat.on and "вкл" or "выкл", G })
		for i, r in rows do local z = l[i] for k = 1, 3 do r[k].Text = z and z[k] or "" if z then r[k].TextColor3 = z[4] end end end
	end
	local function drawRound(m, q, sight)
		rdr.Visible = true
		local k = 0
		local hv = clamp((q.head - q.nose + 180) % 360 - 180, -90, 90) / 90 * 104
		local half = clamp(cam.FieldOfView * 0.8, 6, 60) / 90 * 104
		fan[1].Position = UDim2.new(0.5, hv - half, 0.5, 0) fan[2].Position = UDim2.new(0.5, hv + half, 0.5, 0)
		turn = (os.clock() * 0.9) % 2 beam.Position = UDim2.new(0.5, (turn < 1 and turn or 2 - turn) * 208 - 104, 0.5, 0)
		for _, e in Compass.list() do
			if not e.m then continue end
			local dx, dz = e.m.cf.X - m.cf.X, e.m.cf.Z - m.cf.Z
			local d = math.sqrt(dx * dx + dz * dz) / M
			local z = math.atan2(dx, -dz)
			local b = (deg(z) - q.nose + 180) % 360 - 180
			if abs(b) < 90 and d < 1200 then
				k += 1
				local p = blips[k] if not p then p = node(scr) for _, s in { -1, 1 } do ln(p, s * 5, 0, 3, 15) end ln(p, 0, 0, 10, 3) blips[k] = p end
				p.Visible = true p.Position = UDim2.new(0.5, b / 90 * 104, 0.5, 104 - d / 1200 * 208)
			end
		end
		for i = k + 1, #blips do blips[i].Visible = false end
	end
	local function drawJet(m, q)
		local eye = cam.CFrame.Position
		local on = put(jet, eye + m.cf.LookVector * 1000)
		jet.Visible = on
		jCourse(q.nose) jSpd(q.kmh) jAlt(q.alt)
		if on then
			local px = cam.ViewportSize.Y / 2 / math.tan(rad(cam.FieldOfView / 2)) * rad(1) -- пикселей экрана на градус
			js.Scale = clamp(px / DEG, 0.5, 1.15)
			local gap = px / js.Scale
			local u = m.cf:VectorToObjectSpace(Vector3.yAxis)
			local r = math.atan2(u.X, u.Y)
			local pitch = deg(math.asin(clamp(m.cf.LookVector.Y, -1, 1)))
			local dx, dy = math.sin(r), -math.cos(r)
			for p, h in rung do
				local d = (p - pitch) * gap
				h.Visible = abs(d) < 190
				if h.Visible then h.Position = UDim2.new(0.5, dx * d, 0.5, dy * d) h.Rotation = deg(r) end
			end
			local z = clamp(deg(r), -62, 62)
			bank.Position = UDim2.new(0.5, math.sin(rad(-z)) * 216, 0.5, math.cos(rad(z)) * 216) bank.Rotation = z
		end
		fpv.Visible = q.vel.Magnitude > 20 and put(fpv, eye + q.vel.Unit * 1000)
		local mark = F.mark
		local v, seenIt = nil, false
		if mark then v, seenIt = cam:WorldToViewportPoint(mark) end
		fall.Visible = fpv.Visible and seenIt and v.Z > 0
		if fall.Visible then seg(fall, V2(fpv.Position.X.Offset, fpv.Position.Y.Offset), V2(v.X, v.Y), 2) end
	end
	local function listJet(m, q)
		jv.Text = tostring(floor(q.kmh + 0.5)) ja.Text = tostring(floor(q.alt + 0.5))
		local s = q.s
		mach.Text = string.format("М %.2f", q.kmh / 1225) over.Text = string.format("G %.1f", s and s.g or 1) thr.Text = "Тяга " .. floor(q.thr * 100 + 0.5)
		jv.TextColor3 = s and not s.ground and q.kmh < m.c.stall * 1.08 and RED or G
		local w = q.gun
		w1.Text = w and w.hang and w.name .. " " .. (m.ammo[q.g][1] or 0) or ""
		w2.Text = (m.c.guns[1].ammo[1] or 0) > 0 and "Пушка " .. (m.ammo[1][1] or 0) or "" w3.Text = "Ловушки " .. (m.fl or 0)
		local l = F.lock
		lockBar.Visible = l ~= nil
		if l then
			local top = q.sh and q.sh.reach or 1
			lockM.Position = UDim2.new(0.5, 0, 0.5, 95 - clamp((l.d or 0) / top, 0, 1) * 190)
			lockT.Text = floor((l.d or 0) / M + 0.5) .. " м"
		end
		shoot.Visible = l ~= nil and l.on == true and os.clock() % 0.36 < 0.24
		-- земля меньше чем через 3 секунды
		local p = m.cf.Position + q.vel * 3
		pull.Visible = s ~= nil and not s.ground and q.vel.Y < -18 and p.Y < Ground.height(p.X, p.Z) + 6 and os.clock() % 0.3 < 0.2
	end
	Run:BindToRenderStep("cabHud", Enum.RenderPriority.Camera.Value + 6, function(dt)
		local m = D.mac
		local air = m ~= nil and m.c.air and not m.dead
		local kind = air and m.c.kind or nil
		local inside = air and Cab.inside()
		local sight = kind == "heli" and D.sight == true
		local h, j = kind == "heli" and (inside or sight), kind == "plane" and inside and not D.free
		heli.Visible = h fix.Visible = j if not j then jet.Visible = false end
		scheme(h or j or inside == true)
		if not (h or j) then rdr.Visible = false end
		if not h then noseM.Visible = false for _, l in lim do l.Visible = false end end
		if not j then fpv.Visible, fall.Visible = false, false end
		nest.Visible = h or j or inside == true
		if air and named ~= m.c.id then named = m.c.id cls.Text, model.Text = Ui.up(Set.kind(named)), Ui.up(m.c.name) end
		if not (h or j or inside) then return end
		local q = facts(m)
		acc += dt
		local slow = acc > 0.08
		if slow then acc = 0 end
		if h then drawHeli(m, q, sight) if slow then listHeli(m, q) end end
		if j then drawJet(m, q) if slow then listJet(m, q) end end
		if h or j then drawRound(m, q, sight) end
	end)
end
return Hud
