-- Экран водителя: прицел и куда смотрит ствол, снаряды и зарядка, схема машины из кирпичей, скорость, итог попадания, подсказка «сесть».
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Ui = require(script.Parent.Ui)
local D = require(script.Parent.MachineDrive)
local Hud = { order = 61 }
local C, U = Ui.C, UDim2.fromOffset
local C3 = Color3.fromRGB
local cam = workspace.CurrentCamera
local ICON = { ap = "s_gun", he = "battle", heat = "s_heat", atgm = "s_heat", mg = "s_gun" }

function Hud.start()
	local gui = Ui.gui("Водитель", 6)
	-- прицел: точка взгляда и кольцо ствола
	local aim = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(6, 6), BackgroundColor3 = C.white, BorderSizePixel = 0 })
	Ui.new("UICorner", aim, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", aim, { Thickness = 1.5, Color = C.line })
	local ring = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Size = U(26, 26), BackgroundTransparency = 1 })
	Ui.new("UICorner", ring, { CornerRadius = UDim.new(1, 0) })
	local rs = Ui.new("UIStroke", ring, { Thickness = 2.6, Color = C.white })
	-- оптика: чёрные края и сетка дальности
	local opt = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 0 })
	local eye = Ui.new("Frame", opt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.25, 1.02), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1 })
	Ui.new("UICorner", eye, { CornerRadius = UDim.new(0.24, 0) }) Ui.new("UIStroke", eye, { Thickness = 1400, Color = C3(5, 6, 6) })
	local function ln(x, y, w, h) Ui.new("Frame", opt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), BackgroundColor3 = C3(18, 20, 18), BorderSizePixel = 0 }) end
	for _, s in { -1, 1 } do ln(s * 128, 0, 200, 2) for i = 1, 5 do ln(s * (28 + i * 40), 0, 2, i % 2 == 0 and 16 or 9) end end
	ln(0, 118, 2, 190) for i = 1, 4 do ln(0, 28 + i * 40, i % 2 == 0 and 22 or 12, 2) end

	-- низ по центру: снаряды
	local mid = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -14), Size = U(560, 116), BackgroundTransparency = 1 })
	Ui.fit(mid)
	local slots, reload, setReload = {}, nil, nil
	reload, setReload = Ui.bar(mid, 0, 0, 20, 16, C.yellow, { anchor = Vector2.new(0.5, 0), pos = UDim2.new(0.5, 0, 0, 0) })
	-- низ слева: схема машины
	local left = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -14), Size = U(270, 236), BackgroundTransparency = 1 })
	Ui.fit(left)
	local plate, face = Ui.brick(left, 0, 0, 270, 236, C.sand, { stud = 26 })
	local title = Ui.text(face, "", 10, 6, 250, 26, { title = true, max = 22 })
	local speed = Ui.text(face, "", 134, 166, 126, 34, { title = true, max = 28 })
	local fire = Ui.text(face, "Пожар!", 134, 200, 126, 24, { max = 20, color = C.yellow }) fire.Visible = false
	local scheme = Ui.box(face, 12, 40, 112, 184)
	local list = Ui.box(face, 134, 40, 126, 124)
	local bits: { [string]: any } = {}
	local shown = nil
	local function tone(v, full) return v <= 0 and C.red or v < full * 0.5 and C.orange or v < full and C.yellow or nil end
	local function buildScheme(m)
		scheme:ClearAllChildren() list:ClearAllChildren() bits = {}
		local tank = m.c.kind == "tank"
		local W, H = tank and 74 or 58, 150
		local x0 = (112 - W) / 2
		if tank then
			bits.trackL = Ui.brick(scheme, x0 - 14, 16, 16, H + 6, C.steel, { stud = 8, lip = 4, r = 4, line = 2 })
			bits.trackR = Ui.brick(scheme, x0 + W - 2, 16, 16, H + 6, C.steel, { stud = 8, lip = 4, r = 4, line = 2 })
		else
			for i, id in { "trackL", "trackR" } do bits[id] = Ui.brick(scheme, i == 1 and x0 - 12 or x0 + W - 2, 30, 14, 30, C.steel, { stud = 7, lip = 4, r = 4, line = 2 }) Ui.brick(scheme, i == 1 and x0 - 12 or x0 + W - 2, 118, 14, 30, C.steel, { stud = 7, lip = 4, r = 4, line = 2 }) end
		end
		Ui.brick(scheme, x0, 20, W, H, C.olive, { stud = 12, z = 2, line = 2, lip = 5 })
		local b = m.spec.parts[1].b
		local function at(q, w, h) return 56 + q.at.X / b.nx * W * 0.86 - w / 2, 20 + H / 2 + q.at.Z / b.nz * H * 0.9 - h / 2 end
		local turret = Ui.new("Frame", scheme, { AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1, Size = U(10, 10), Position = U(56, 20 + H * (0.5 + (m.spec.parts[2].pivot.Z) / b.nz)), ZIndex = 3 })
		Ui.brick(turret, 5 - 4, -70, 8, 60, C.olive, { stud = 0, z = 3, line = 2, lip = 2, r = 2 })
		Ui.brick(turret, 5 - (tank and 23 or 15), tank and -24 or -16, tank and 46 or 30, tank and 54 or 32, C.olive, { stud = 11, z = 3, line = 2, lip = 4 })
		bits.turret = turret
		for _, q in m.c.mods do
			if q.crew then continue end
			local w, h = q.id == "engine" and 34 or 16, q.id == "engine" and 24 or 16
			local x, y = at(q, w, h)
			local z = q.part == "hull" and 4 or 5
			bits[q.id] = Ui.brick(scheme, x, y, w, h, C.green, { stud = 8, z = z, line = 1.6, lip = 3, r = 3 })
		end
		-- экипаж человечками из двух деталей
		local n = 0
		for _, q in m.c.mods do
			if not q.crew then continue end
			local x, y = (n % 2) * 64, math.floor(n / 2) * 62
			local f = Ui.box(list, x, y, 60, 58)
			local head = Ui.brick(f, 21, 0, 18, 17, C3(250, 206, 120), { stud = 0, lip = 3, line = 2, r = 5 })
			local body = Ui.brick(f, 14, 17, 32, 21, C.green, { stud = 8, lip = 4, line = 2, r = 4 })
			Ui.text(f, Cat.ModName[q.id], -2, 40, 64, 14, { max = 10, line = 1.8 })
			bits[q.id] = body bits["h_" .. q.id] = head
			n += 1
		end
	end
	local function paint(m)
		for _, q in m.c.mods do
			local v = m.mods[q.id] or q.hp
			if bits[q.id] then Ui.paint(bits[q.id], tone(v, q.hp) or C.green) end
			if bits["h_" .. q.id] then Ui.paint(bits["h_" .. q.id], v <= 0 and C.grey or C3(250, 206, 120)) end
		end
		for _, id in { "trackL", "trackR" } do Ui.paint(bits[id], tone(m.mods[id], 100) or C.steel) end
	end
	local function buildShells(m)
		for _, s in slots do s.b:Destroy() end
		slots = {}
		local all = {}
		for i, s in m.c.guns[1].shells do table.insert(all, { g = 1, s = i, sh = s, key = tostring(i) }) end
		if m.c.guns[2] then table.insert(all, { g = 2, s = 1, sh = m.c.guns[2].shells[1], key = "Пробел", name = m.c.guns[2].name }) end
		local w = 104
		local x0 = 280 - (#all * (w + 8) - 8) / 2
		for i, q in all do
			local b, f = Ui.brick(mid, x0 + (i - 1) * (w + 8), 36, w, 78, C.olive, { stud = 20 })
			Ui.icon(f, ICON[q.sh.kind], 6, 6, 34, 34)
			q.count = Ui.text(f, "", 42, 8, w - 50, 30, { title = true, max = 24, right = true })
			Ui.text(f, q.name or (m.c.guns[1].mg and #m.c.guns[1].shells == 1 and m.c.guns[1].name or q.sh.name), 6, 45, w - 12, 18, { max = 12, line = 2 })
			local kb = Ui.brick(b, 0, 0, #q.key > 2 and 58 or 22, 20, C.white, { stud = 0, lip = 3, line = 2, r = 4, z = 6, anchor = Vector2.new(0.5, 0.5), pos = UDim2.new(0, #q.key > 2 and 30 or 11, 0, 0) })
			Ui.text(kb, q.key, 2, 0, #q.key > 2 and 54 or 18, 17, { max = 13, line = 0, color = C.line, z = 7 })
			q.b = b
			slots[i] = q
		end
	end

	-- итог попадания: строки под прицелом
	local feed = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.5, 64), Size = U(420, 150), BackgroundTransparency = 1 })
	Ui.fit(feed)
	Ui.new("UIListLayout", feed, { HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 5), SortOrder = Enum.SortOrder.LayoutOrder })
	local order = 0
	local function say(text, color)
		order -= 1
		local w = 40 + utf8.len(text) * 12
		local hold = Ui.new("Frame", feed, { Size = U(w, 36), BackgroundTransparency = 1, LayoutOrder = order })
		local b, f = Ui.brick(hold, 0, 0, w, 34, color, { stud = 14, lip = 5, anchor = Vector2.new(0.5, 0.5), pos = UDim2.fromScale(0.5, 0.5) })
		Ui.text(f, text, 8, 3, w - 16, 23, { title = true, max = 19 })
		Ui.pop(b, 0.6)
		task.delay(2.2, function() hold:Destroy() end)
	end
	Hud.say = say
	local WORD = { rico = { "Рикошет", C.steel }, no = { "Не пробил", C.steel }, era = { "Сработала защита", C.orange }, pen = { "Пробитие", C.green } }
	D.onResult = function(res, info, dead)
		if WORD[res] then say(WORD[res][1], WORD[res][2]) end
		for _, id in info or {} do
			if Cat.ModName[id] then say(Cat.ModName[id] .. (id:find("track") and " сбита" or (id == "ammo" or id == "rack") and " горит" or id == "fuel" and " пробит" or " выбит"), C.yellow) end
		end
		if dead then say("Уничтожен", C.red) end
	end

	-- подсказка «сесть»
	local hint = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -120), Size = U(300, 52), BackgroundTransparency = 1, Visible = false })
	Ui.fit(hint)
	local hb, hf = Ui.brick(hint, 0, 0, 300, 52, C.olive, { stud = 22 })
	local kb = Ui.brick(hf, 9, 7, 32, 32, C.white, { stud = 0, lip = 4, line = 2, z = 3 })
	Ui.text(kb, "E", 3, 2, 26, 24, { max = 22, line = 0, color = C.line, z = 4 })
	local ht = Ui.text(hf, "", 50, 8, 240, 30, { title = true, max = 22, left = true })
	-- ремонт
	local fix = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 74), Size = U(320, 70), BackgroundTransparency = 1, Visible = false })
	Ui.fit(fix)
	local ft = Ui.text(fix, "", 0, 0, 320, 26, { title = true, max = 21 })
	local _, setFix = Ui.bar(fix, 0, 0, 16, 16, C.green, { anchor = Vector2.new(0.5, 0), pos = UDim2.new(0.5, 0, 0, 32) })

	local function refresh()
		local m = D.mac
		hint.Visible = not m and D.near ~= nil
		if hint.Visible then ht.Text = "Сесть: " .. D.near.c.name end
		mid.Visible, left.Visible, aim.Visible, ring.Visible = m ~= nil, m ~= nil, m ~= nil, m ~= nil
		if not m then shown = nil return end
		if shown ~= m then shown = m title.Text = m.c.name buildScheme(m) buildShells(m) end
		for _, q in slots do
			q.count.Text = tostring(m.ammo[q.g][q.s] or 0)
			Ui.paint(q.b, (m.ammo[q.g][q.s] or 0) <= 0 and C.grey or q.g == 1 and q.s == D.shell and #m.c.guns[1].shells > 1 and C.yellow or C.olive)
		end
	end
	D.Changed:Connect(refresh)
	refresh()
	local acc = 0
	Run:BindToRenderStep("machineHud", Enum.RenderPriority.Camera.Value + 4, function(dt)
		local m = D.mac
		opt.Visible = m ~= nil and D.sight
		local fx = D.fixing
		fix.Visible = fx ~= nil and os.clock() - fx.t < 1.4
		if fix.Visible then ft.Text = "Чиним: " .. (Cat.ModName[fx.id] or "") setFix(fx.k) end
		if not m then return end
		if D.gun then
			local p, on = cam:WorldToViewportPoint(D.gun)
			ring.Visible = on
			ring.Position = U(p.X, p.Y)
			local ready = not D.reload or os.clock() - D.reload.t >= D.reload.T
			rs.Color = (D.off or 0) > 0.04 and C.orange or ready and C.white or C.grey
		end
		acc += dt
		if acc < 0.06 then return end
		acc = 0
		local w = m.c.guns[1]
		reload.Visible = not w.mg
		if not w.mg then local k = D.reload and math.clamp((os.clock() - D.reload.t) / D.reload.T, 0, 1) or 1 setReload(k, k >= 1 and C.green or C.yellow) end
		speed.Text = math.floor(math.abs(m.v) + 0.5) .. " км/ч"
		if m.c.guns[1].mg or m.c.guns[2] then for _, q in slots do local n = tostring(m.ammo[q.g][q.s] or 0) if q.count.Text ~= n then q.count.Text = n end end end
		if bits.turret then bits.turret.Rotation = -math.deg(m.yaw) end
		fire.Visible = m.onFire == true
		paint(m)
	end)
end
return Hud
