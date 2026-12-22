-- Экран в технике: прицел и куда смотрит ствол, снаряды и зарядка, схема машины с модулями, скорость, итог попадания, подсказки.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Ui = require(script.Parent.Ui)
local D = require(script.Parent.MachineDrive)
local Hud = { order = 61 }
local C, U = Ui.C, UDim2.fromOffset
local C3 = Color3.fromRGB
local cam = workspace.CurrentCamera
local S = 0.357 -- кубик техники в стадах
local ICON = { ap = "sh_ap", he = "sh_he", heat = "sh_heat", atgm = "sh_atgm", mg = "sh_mg" }
local SHORT = { ["Осколочно-фугасный"] = "Фугасный" }
local REACH = { t90m = 21, m1a2 = 21, leo2 = 21, btr80 = 11.5, btr82 = 12.9, m1151 = 8.6, m1151t = 6.5 } -- ствол вперёд от оси башни на снимке
local WHEELS = { btr80 = { -26, -10, 8, 24, 13.5 }, btr82 = { -26, -10, 8, 24, 13.5 }, m1151 = { -16, 16, 10.5 }, m1151t = { -16, 16, 10.5 } } -- места колёс вдоль, последнее число: вбок
local GLYPH = { engine = { "m_engine", 32 }, fuel = { "m_fuel", 20 }, ammo = { "m_ammo", 23 }, rack = { "m_ammo", 19 }, breech = { "m_breech", 24 } }

function Hud.start()
	local gui = Ui.gui("Техника", 6)
	-- прицел: точка взгляда и кольцо ствола
	local aim = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(5, 5), BackgroundColor3 = C.bone, BorderSizePixel = 0 })
	Ui.new("UICorner", aim, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", aim, { Thickness = 1, Color = C.ink, Transparency = 0.3 })
	local ring = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Size = U(24, 24), BackgroundTransparency = 1 })
	Ui.new("UICorner", ring, { CornerRadius = UDim.new(1, 0) })
	local rs = Ui.new("UIStroke", ring, { Thickness = 2, Color = C.bone })
	-- оптика: чёрные края, сетка, метры до цели
	local opt = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 0 })
	local eye = Ui.new("Frame", opt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.25, 1.02), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1 })
	Ui.new("UICorner", eye, { CornerRadius = UDim.new(0.24, 0) }) Ui.new("UIStroke", eye, { Thickness = 1400, Color = C3(5, 6, 6) })
	local net = Ui.new("Frame", opt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(10, 10), BackgroundTransparency = 1 })
	Ui.fit(net)
	local function ln(x, y, w, h) Ui.new("Frame", net, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), BackgroundColor3 = C3(18, 20, 18), BorderSizePixel = 0 }) end
	for _, s in { -1, 1 } do ln(s * 128, 0, 200, 2) for i = 1, 5 do ln(s * (28 + i * 40), 0, 2, i % 2 == 0 and 16 or 9) end end
	ln(0, 118, 2, 190) for i = 1, 4 do ln(0, 28 + i * 40, i % 2 == 0 and 22 or 12, 2) end
	local meter = Ui.text(net, "", 96, 22, 170, 28, { max = 24, left = true, low = true, color = C3(255, 196, 84) })

	-- низ по центру: снаряды, зарядка, строка с местом
	local mid = Ui.dock(gui, 0.5, 1, 0, -14, 660, 176)
	local rBar, setReload = Ui.bar(mid, 165, 48, 330, 24)
	local slots = {}
	local role = Ui.box(mid, 0, 12, 660, 28)
	local roleT, roleAt = nil, 0
	local function showRole(m)
		role:ClearAllChildren()
		Ui.new("UIListLayout", role, { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder })
		local n = 0
		local function word(s, color) n += 1 local t = Ui.text(role, s, 0, 0, 10, 26, { max = 19, color = color }) t.TextScaled = false t.TextSize = 19 t.AutomaticSize = Enum.AutomaticSize.X t.Size = U(0, 26) t.LayoutOrder = n end
		local function key(s) n += 1 Ui.tag(role, s, 0, 0, 26, { LayoutOrder = n }) end
		local busy = 0 for _, id in m.seats do if id ~= 0 then busy += 1 end end
		word(Cat.seat(m.c, D.seat or 1), C.amber)
		if not D.hold and D.seat ~= 1 then word("занято " .. busy .. " из " .. #m.seats, C.dim) end
		key("F") word("пересесть") key("E") word("выйти")
	end
	-- слева: шильдик с именем и скоростью, под ним схема
	local left = Ui.touch and Ui.dock(gui, 0, 0, 14, 62, 284, 298) or Ui.dock(gui, 0, 1, 14, -14, 284, 298)
	local head = Ui.plate(left, "feed", 0, 0, 284, 62)
	local title = Ui.text(head, "", 20, 17, 158, 28, { max = 22, left = true, z = 2 })
	local speed = Ui.text(head, "", 180, 17, 84, 28, { max = 22, right = true, z = 2, low = true })
	local plate = Ui.plate(left, "status", 0, 63, 284, 235)
	local field = Ui.box(plate, 22, 22, 240, 191, { ZIndex = 2 })
	local fire = Ui.text(plate, "Пожар", 176, 184, 84, 26, { max = 22, right = true, color = C.red, heavy = true, z = 9 }) fire.Visible = false
	local bits: { [string]: any } = {}
	local turret, shown = nil, nil
	local function tone(v, full) return v <= 0 and C.red or v < full * 0.99 and C.amber or nil end
	local function buildScheme(m)
		field:ClearAllChildren() bits = {}
		local id = m.c.id
		local h, t = m.spec.parts[1].b, m.spec.parts[2].pivot.Z * S
		local half = h.nz / 2 * S
		local front = math.max(half, (REACH[id] or half) - t)
		local kf = math.min(187 / (front + half), 9)
		local cx, cy = 120, 95.5 + (front - half) / 2 * kf
		local function at(p, name, x, z, w, hh, zi, pr) local q = pr or {} q.AnchorPoint = Vector2.new(0.5, 0.5) q.ZIndex = zi return Ui.img(p, name, x, z, w, hh, q) end
		at(field, "h_" .. id, cx, cy, 34 * 300 / 512 * kf, 34 * kf, 2)
		-- ходовая: подсветка сбитой гусеницы или колёс
		for i, side in { "trackL", "trackR" } do
			local sx = i == 1 and -1 or 1
			local l = {}
			if WHEELS[id] then
				local W = WHEELS[id]
				for j = 1, #W - 1 do local w = at(field, "m_wheel", cx + sx * W[#W] * S * kf, cy + W[j] * S * kf, 3.4 * S * kf, 11.5 * S * kf, 3, { ScaleType = Enum.ScaleType.Stretch }) table.insert(l, w) end
			else
				local w = Ui.new("Frame", field, { AnchorPoint = Vector2.new(0.5, 0.5), Position = U(cx + sx * (h.nx / 2 - 3) * S * kf, cy), Size = U(5.6 * S * kf, h.nz * 0.9 * S * kf), BorderSizePixel = 0, ZIndex = 3 })
				Ui.new("UICorner", w, { CornerRadius = UDim.new(0, 4) })
				at(w, "m_track", 0, 0, 0, 0, 4, { ScaleType = Enum.ScaleType.Stretch, ImageTransparency = 0.35 })
				w.ImageLabel.Position = UDim2.fromScale(0.5, 0.5) w.ImageLabel.Size = UDim2.fromScale(0.8, 1)
				table.insert(l, w)
			end
			bits[side] = l
		end
		turret = Ui.box(field, cx, cy + t * kf, 0, 0, { ZIndex = 5 })
		at(turret, "t_" .. id, 0, 0, 42 * kf, 42 * kf, 5)
		for _, q in m.c.mods do
			local g = q.crew and { "m_crew", 19 } or GLYPH[q.id]
			if not g then continue end
			local on = q.part ~= "hull"
			local x, z = q.at.X * S * kf, q.at.Z * S * kf
			if m.c.kind == "wheel" and q.crew and q.part == "hull" and #m.c.mods > 5 then x *= 1.15 end
			local w = g[2] * (m.c.kind == "tank" and 1 or 1.1)
			local f = Ui.new("Frame", on and turret or field, { AnchorPoint = Vector2.new(0.5, 0.5), Position = on and U(x, z - t * kf) or U(cx + x, cy + z), Size = U(w + 7, w + 7), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = on and 7 or 6 })
			Ui.new("UICorner", f, { CornerRadius = UDim.new(1, 0) })
			local ic = Ui.img(f, g[1], 0, 0, 0, 0, { ZIndex = 2, AnchorPoint = Vector2.new(0.5, 0.5) }) ic.Position = UDim2.fromScale(0.5, 0.5) ic.Size = U(w, w)
			bits[q.id] = { f }
		end
	end
	local function paint(m)
		for _, q in m.c.mods do
			local b = bits[q.id]
			if b then local c = tone(m.mods[q.id] or q.hp, q.hp) b[1].BackgroundTransparency = c and 0.12 or 1 if c then b[1].BackgroundColor3 = c end end
		end
		for _, id in { "trackL", "trackR" } do
			local c = tone(m.mods[id], 100)
			for _, w in bits[id] do if w:IsA("Frame") then w.Visible = c ~= nil if c then w.BackgroundColor3 = c end else w.ImageColor3 = c or C3(92, 94, 90) end end
		end
	end
	local function buildShells(m)
		for _, s in slots do s.b:Destroy() end
		slots = {}
		local all = {}
		local G = m.c.guns
		if D.hold == "main" then
			for i, s in G[1].shells do table.insert(all, { g = 1, s = i, sh = s, key = tostring(i), name = #G[1].shells == 1 and G[1].name or SHORT[s.name] or s.name, pic = G[1].mg and G[1].name:find("30") and "sh_auto" or ICON[s.kind] }) end
			if G[2] then table.insert(all, { g = 2, s = 1, sh = G[2].shells[1], key = "Пробел", name = G[2].name, pic = "sh_mg" }) end
		elseif D.hold == "mg" and G[3] then table.insert(all, { g = 3, s = 1, sh = G[3].shells[1], key = "ЛКМ", name = G[3].name, pic = "sh_mg" }) end
		if #all == 1 then all[1].key = "ЛКМ" end
		local w = 126
		local x0 = 330 - (#all * (w + 6) - 6) / 2
		for i, q in all do
			q.b = Ui.plate(mid, "slot", x0 + (i - 1) * (w + 6), 80, w, 96, { button = true })
			Ui.img(q.b, q.pic, 18, 25, 90, 44, { ZIndex = 2 })
			q.count = Ui.text(q.b, "", 60, 11, 54, 21, { max = 19, right = true, z = 3, low = true })
			Ui.text(q.b, q.name, 12, 66, w - 24, 19, { max = 15, z = 3, color = C.dim })
			Ui.tag(q.b, q.key, 10, 10, 20, { ZIndex = 3 })
			q.b.Activated:Connect(function() if q.g == 1 and #G[1].shells > 1 then D.pick(q.s) end end)
			slots[i] = q
		end
	end

	-- итог попадания: строки под прицелом, новая снизу
	local feed = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.5, 46), Size = U(420, 170), BackgroundTransparency = 1 })
	Ui.fit(feed)
	Ui.new("UIListLayout", feed, { HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 1), SortOrder = Enum.SortOrder.LayoutOrder })
	local order, live = 0, {}
	local function say(text, color, big)
		order += 1
		local t = Ui.text(feed, text, 0, 0, 420, big and 30 or 24, { max = big and 27 or 21, color = color, heavy = big }) t.LayoutOrder = order
		table.insert(live, t)
		if #live > 6 then table.remove(live, 1):Destroy() end
		Ui.pop(t, 0.7)
		task.delay(2.4, function() local i = table.find(live, t) if i then table.remove(live, i) t:Destroy() end end)
	end
	Hud.say = say
	local WORD = { rico = { "Рикошет", C.dim }, no = { "Не пробил", C.dim }, era = { "Сработала защита", C.amber }, pen = { "Пробитие", C.green } }
	D.onResult = function(res, info, dead)
		if WORD[res] then say(WORD[res][1], WORD[res][2], true) end
		if not dead or #(info or {}) < 5 then
			for _, id in info or {} do
				if Cat.ModName[id] then say(Cat.ModName[id] .. (id:find("track") and " сбита" or (id == "ammo" or id == "rack") and " горит" or id == "fuel" and " пробит" or " выбит"), C.amber) end
			end
		end
		if dead then say("Уничтожен", C.red, true) end
	end

	-- подсказка «сесть»
	local hint = Ui.dock(gui, 0.5, 1, 0, -92, 290, 63)
	Ui.plate(hint, "feed", 0, 0, 290, 63)
	Ui.tag(hint, "E", 24, 18, 27, { ZIndex = 2 })
	local ht = Ui.text(hint, "", 68, 17, 200, 29, { max = 21, left = true, z = 2 })
	hint.Visible = false
	-- ремонт
	local fix = Ui.dock(gui, 0.5, 0, 0, 70, 320, 96)
	Ui.plate(fix, "feed", 15, 0, 290, 63)
	local ft = Ui.text(fix, "", 36, 17, 248, 29, { max = 21, z = 2 })
	local _, setFix = Ui.bar(fix, 15, 68, 290, 21)
	fix.Visible = false

	local lastSeat = nil
	local function refresh()
		local m = D.mac
		hint.Visible = not m and D.near ~= nil
		if hint.Visible then ht.Text = Ui.up("Сесть: " .. D.near.c.name) end
		mid.Visible, left.Visible = m ~= nil, m ~= nil
		if not m then shown, lastSeat = nil, nil aim.Visible, ring.Visible = false, false return end
		aim.Visible = D.hold ~= nil ring.Visible = D.hold ~= nil
		if shown ~= m then shown = m title.Text = Ui.up(m.c.name) buildScheme(m) lastSeat = nil end
		local seat = (D.seat or 0) .. (D.hold or "")
		if lastSeat ~= seat then lastSeat = seat buildShells(m) showRole(m) roleAt = os.clock() end
		for _, q in slots do
			local n = m.ammo[q.g][q.s] or 0
			q.count.Text = tostring(n)
			q.count.TextColor3 = n > 0 and C.bone or C.red
			Ui.set(q.b, n > 0 and q.g == 1 and q.s == D.shell and #m.c.guns[1].shells > 1 and "slotOn" or "slot")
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
		if fix.Visible then ft.Text = Ui.up("Чиним: " .. (Cat.ModName[fx.id] or "")) setFix(fx.k, C.green) end
		if not m then return end
		if D.gun and D.hold then
			local p, on = cam:WorldToViewportPoint(D.gun)
			ring.Visible = on
			ring.Position = U(p.X, p.Y)
			local ready = not D.reload or os.clock() - D.reload.t >= D.reload.T
			rs.Color = (D.off or 0) > 0.04 and C.amber or ready and C.bone or C.dim
		end
		acc += dt
		if acc < 0.06 then return end
		acc = 0
		role.Visible = #live == 0 and (os.clock() - roleAt < 7 or not D.hold)
		local w = m.c.guns[1]
		rBar.Visible = D.hold == "main" and not w.mg
		if rBar.Visible then local v = D.reload and math.clamp((os.clock() - D.reload.t) / D.reload.T, 0, 1) or 1 setReload(v, v >= 1 and C.green or C.amber) end
		speed.Text = math.floor(math.abs(m.v) + 0.5) .. " км/ч"
		if opt.Visible then local d = D.aim and (D.aim - cam.CFrame.Position).Magnitude or 1e5 meter.Text = d < 4900 and math.floor(d / 3.57 + 0.5) .. " м" or "" end
		for _, q in slots do if q.sh.kind == "mg" or w.mg then local n = tostring(m.ammo[q.g][q.s] or 0) if q.count.Text ~= n then q.count.Text = n end end end
		if turret then turret.Rotation = -math.deg(m.yaw) end
		fire.Visible = m.onFire == true and os.clock() % 0.8 < 0.55
		paint(m)
	end)
end
return Hud
