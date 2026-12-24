-- Экран в технике: прицел и куда смотрит ствол, снаряды и зарядка, схема машины с модулями, скорость, итог попадания, подсказки.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Keys = require(script.Parent.UiKeys)
local Ui = require(script.Parent.Ui)
local D = require(script.Parent.MachineDrive)
local Aim = require(script.Parent.MachineAim)
local Fly = require(script.Parent.MachineFly)
local Air = require(RS.Shared.Air)
local Mech = require(RS.Shared.Mech)
local MW = require(script.Parent.MachineWorld)
local Cab = require(script.Parent.MachineCab)
local Hud = { order = 61 }
local C, U = Ui.C, UDim2.fromOffset
local C3 = Color3.fromRGB
local cam = workspace.CurrentCamera
local S = 0.357 -- кубик техники в стадах
local ICON = { ap = "sh_ap", he = "sh_he", heat = "sh_heat", atgm = "sh_atgm", mg = "sh_mg" }
-- картинка боеприпаса: ракеты, автоматическая пушка, пулемёт или снаряд
local function pic(w, s) return (w.sam or w.salvo or s.kind == "atgm") and "sh_atgm" or w.mg and (s.kind ~= "mg" and "sh_auto" or "sh_mg") or ICON[s.kind] or "sh_he" end
local SHORT = { ["Осколочно-фугасный"] = "Фугасный" }
local REACH = { t90m = 21, m1a2 = 21, leo2 = 21, btr80 = 6.8, btr82 = 10.1, m1151 = 6.4, m1151t = 6.2 } -- ствол вперёд от оси башни на снимке
local WHEELS = { btr80 = { -20, -6.5, 10.5, 24, 12.6 }, btr82 = { -20, -6.5, 10.5, 24, 12.6 }, m1151 = { -16.2, 16.8, 10 }, m1151t = { -16.2, 16.8, 10 } } -- места колёс вдоль, последнее число: вбок
-- снимки авиации сверху: сторона кадра и сдвиг середины в стадах (art/icons/hud/top.json)
-- длинные машины сняты сверху мельче, во столько раз. Отсюда же числа берут scheme.py, radar.py и build.py plan
local WIDE = { patriot = 1.42, dome = 1.42, archer = 1.42, puls = 1.42, tornado = 1.42, groza = 1.42, maus = 1.42 }
local TOP = {
	ah64 = { 64.69, 0, 6.63 },
	ka50 = { 55.38, 1.34, 4.32 },
	mi2 = { 51.92, 1.68, 8.94 },
	ah1 = { 50.9, 0, 7.74 },
	oh58 = { 45.56, 0, 4.31 },
	z10 = { 58.48, -0.19, 5.22 },
	t129 = { 50.7, -0.27, 3.44 },
	b2 = { 193.03, 0, -0.18 },
	f4 = { 71.34, 0, -1.43 },
	m3 = { 193.97, 0, -3.39 },
	mi24 = { 77.16, -0.66, 6.75 },
	mig21 = { 57.73, 0, -4.11 },
	mig23 = { 64.35, 0, -0.54 },
	mig25 = { 86.6, 0, -2.45 },
	mig27 = { 65.09, 0, -0.89 },
	mig29 = { 64.08, 0, 0.05 },
	mig31 = { 83.95, 0, -2.8 },
	mig35 = { 64.08, 0, 0.05 },
	sr71 = { 123.18, 0, -1.61 },
	su17 = { 70.86, 0, -2.38 },
	su24 = { 88.62, 0, -3.04 },
	su25 = { 55.89, 0, -0.36 },
	su27 = { 85.86, 0, -2.59 },
	su30 = { 85.86, 0, -2.59 },
	su33 = { 84.94, 0, -3.03 },
	su34 = { 89.35, 0, -0.89 },
	su35 = { 85.86, 0, -2.59 },
	su57 = { 76.12, 0, -0.89 },
	tu160 = { 201.87, 0, 3.03 },
	uh60 = { 73.63, 0, 8.15 },
}
local GLYPH = { engineL = { "m_engine", 24 }, engineR = { "m_engine", 24 }, engine = { "m_engine", 32 }, fuel = { "m_fuel", 20 }, ammo = { "m_ammo", 23 }, rack = { "m_ammo", 19 }, breech = { "m_breech", 24 } }

function Hud.start()
	local gui = Ui.gui("Техника", 6)
	-- прицел: точка взгляда и кольцо ствола
	local aim = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(5, 5), BackgroundColor3 = C.bone, BorderSizePixel = 0 })
	Ui.new("UICorner", aim, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", aim, { Thickness = 1, Color = C.ink, Transparency = 0.3 })
	local ring = Ui.img(gui, "r_gun", 0, 0, 50, 50, { AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 2 }) Ui.fit(ring)
	-- пробьёт ли этот снаряд то место, куда смотрит ствол: зелёная точка да, жёлтая на грани, красная нет (наклон листа уже учтён)
	local pip = Ui.new("Frame", gui, { Name = "pip", AnchorPoint = Vector2.new(0.5, 0.5), Size = U(9, 9), BackgroundColor3 = C.green, BorderSizePixel = 0, Visible = false, ZIndex = 5 }) Ui.fit(pip)
	Ui.new("UICorner", pip, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", pip, { Thickness = 1.6, Color = C.ink, Transparency = 0.15 })
	local PIP = { [1] = C3(122, 214, 74), [0] = C3(255, 196, 60), [-1] = C3(236, 66, 48) }
	-- оптика: чёрные края, сетка, метры до цели
	local opt = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 0 })
	local eye = Ui.new("Frame", opt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.25, 1.02), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1 })
	Ui.new("UICorner", eye, { CornerRadius = UDim.new(0.24, 0) }) Ui.new("UIStroke", eye, { Thickness = 1400, Color = C3(5, 6, 6) })
	local net = Ui.new("Frame", opt, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(10, 10), BackgroundTransparency = 1 })
	Ui.fit(net)
	local function ln(x, y, w, h) Ui.new("Frame", net, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), BackgroundColor3 = C3(18, 20, 18), BorderSizePixel = 0 }) end
	for _, s in { -1, 1 } do ln(s * 144, 0, 200, 2) for i = 1, 5 do ln(s * (44 + i * 40), 0, 2, i % 2 == 0 and 16 or 9) end end -- середина пустая: там кольцо перезарядки
	ln(0, 139, 2, 190) for i = 1, 4 do ln(0, 44 + i * 40, i % 2 == 0 and 22 or 12, 2) end
	local meter = Ui.text(net, "", 52, 14, 170, 28, { max = 24, left = true, low = true, color = C3(255, 196, 84) })

	-- перезарядка вокруг прицела, как в World of Tanks: деления загораются по часовой стрелке, рядом секунды. Стоит на метке ствола, туда смотрит дуло. Готово: кольцо вспыхнуло зелёным и растаяло
	local timer = Ui.new("Frame", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(80, 80), BackgroundTransparency = 1, Visible = false, ZIndex = 3 })
	Ui.fit(timer)
	local wheel = Ui.new("Frame", timer, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(80, 80), BackgroundTransparency = 1 })
	local grow = Ui.new("UIScale", wheel, {})
	local base = Ui.img(wheel, "r_base", 0, 0, 80, 80)
	local arcs = {}
	for k = 0, 1 do -- правая и левая половины: каждая видна только в своей части круга
		local half = Ui.new("Frame", wheel, { Position = U(k == 0 and 40 or 0, 0), Size = U(40, 80), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 2 })
		local i = Ui.img(half, "r_fill", k == 0 and -40 or 0, 0, 80, 80)
		arcs[k + 1] = { i = i, g = Ui.new("UIGradient", i, { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0), NumberSequenceKeypoint.new(0.5, 1), NumberSequenceKeypoint.new(1, 1) }) }) }
	end
	local head = Ui.img(wheel, "r_head", 0, 0, 80, 80, { ZIndex = 3, ImageColor3 = C3(255, 232, 186) })
	local lText = Ui.text(timer, "", 87, 0, 80, 28, { max = 25, left = true, low = true, heavy = true, z = 4 })
	local function reload(m, x, y) -- x, y: метка ствола на экране; ствол смотрит мимо экрана: только секунды у точки взгляда
		local r = D.reload
		local left = r and r.t + r.T - os.clock() or -9
		timer.Visible = left > -0.4 and D.hold == "main" and not m.c.guns[1].mg and not m.c.air and not m.dead
		if not timer.Visible then return end
		wheel.Visible = x ~= nil
		timer.Position = x and U(x, y) or UDim2.fromScale(0.5, 0.5)
		local k, gone = math.clamp(1 - left / r.T, 0, 1), math.clamp(-left / 0.4, 0, 1)
		arcs[1].g.Rotation, arcs[2].g.Rotation = math.min(k * 360, 180), math.max(k * 360, 180)
		local col = C.amber:Lerp(C.green, math.clamp((k - 0.8) / 0.2, 0, 1))
		for _, a in arcs do a.i.ImageColor3, a.i.ImageTransparency = col, gone end
		base.ImageTransparency, grow.Scale = gone, 1 + 0.22 * gone * (2 - gone)
		head.Visible, head.Rotation = left > 0, k * 360
		lText.Text = left > 0 and string.format("%.1f", left):gsub("%.", ",") or ""
	end

	-- низ по центру: снаряды, строка с местом
	local mid = Ui.dock(gui, 0.5, 1, 0, -14, 660, 176)
	local slots = {}
	-- подсказка с кнопками: мелко над схемой слева, гаснет через несколько секунд после посадки
	local left = Ui.touch and Ui.dock(gui, 0, 0, 14, 62, 284, 298) or Ui.dock(gui, 0, 1, 14, -14, 284, 298)
	local role = Ui.box(left, 6, -30, 560, 22) -- едет вместе с плашкой, поэтому никогда под неё не попадает
	local roleT, roleAt = nil, 0
	local function showRole(m)
		role:ClearAllChildren()
		Ui.new("UIListLayout", role, { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Left, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder })
		local n = 0
		local function word(s, color) n += 1 local t = Ui.text(role, s, 0, 0, 10, 20, { max = 14, color = color }) t.TextScaled = false t.TextSize = 14 t.AutomaticSize = Enum.AutomaticSize.X t.Size = U(0, 20) t.LayoutOrder = n end
		local function key(s) n += 1 Ui.tag(role, s, 0, 0, 20, { LayoutOrder = n }) end
		local busy = 0 for _, id in m.seats do if id ~= 0 then busy += 1 end end
		word(Cat.seat(m.c, D.seat or 1), C.amber)
		if not D.hold and D.seat ~= 1 then word("занято " .. busy .. " из " .. #m.seats, C.dim) end
		local p = D.group()
		if m.c.seats > 1 and p ~= "p_" then key(Keys.label(p .. "seat")) word("пересесть") end
		if m.c.air and Cab.has(m) and D.hold == "main" then key(Keys.label(p .. "cab")) word("вид") end
		key(Keys.label("use")) word(m.c.air and "выйти, в воздухе держать" or "выйти")
		if not Ui.touch then key(Keys.label("keys")) word("управление") end
	end
	-- слева: шильдик с именем и скоростью, под ним схема
	local head = Ui.plate(left, "feed", 0, 0, 284, 62)
	local title = Ui.text(head, "", 20, 17, 158, 28, { max = 22, left = true, z = 2 })
	local speed = Ui.text(head, "", 180, 17, 84, 28, { max = 22, right = true, z = 2, low = true })
	local plate = Ui.plate(left, "status", 0, 63, 284, 235)
	local field = Ui.box(plate, 22, 22, 240, 191, { ZIndex = 2 })
	Hud.field = field -- глазами лётчика плашки нет, схему забирает MachineCabHud
	local fire = Ui.text(plate, "Пожар", 176, 184, 84, 26, { max = 22, right = true, color = C.red, heavy = true, z = 9 }) fire.Visible = false
	local bits: { [string]: any } = {}
	local turret, shown = nil, nil
	-- жёлтый: повреждено, чем хуже, тем рыжее; красный: пробито насквозь и не работает
	local function tone(v, full) return v <= 0 and C.red or v < full * 0.99 and C3(250, 206, 48):Lerp(C3(240, 96, 40), math.clamp(1 - v / full, 0, 1) ^ 1.6) or nil end
	-- светящийся кусок схемы: k место в сетке 4 в ряд (tools/icons/scheme.py)
	local function glow(p, id, k, x, y, w, z)
		local i = Ui.img(p, "x_" .. id, x, y, w, w, { AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = z, Visible = false })
		i.ImageRectOffset, i.ImageRectSize = Vector2.new((k - 1) % 4 * 256, math.floor((k - 1) / 4) * 256), Vector2.new(256, 256)
		return i
	end
	local dots, spot = 0, nil :: any
	-- в какой кусок попала пробоина
	local function whose(m, part, p)
		local c = m.c
		if c.kind == "plane" and math.abs(p.X) > c.wing * 0.15 and p.Z > -c.len * 0.2 then return p.Z > c.len * 0.34 and "tail" or p.X < 0 and "wingL" or "wingR" end
		if c.kind == "tank" and part == "hull" and math.abs(p.X) > m.spec.parts[1].b.nx / 2 * S - 2 then return p.X < 0 and "trackL" or "trackR" end
		local best, id = 1e9, nil
		for _, q in c.mods do
			if (q.part == "hull") ~= (part == "hull") or c.air and (q.id:sub(1, 4) == "wing" or q.id == "tail" or q.id == "rotor") then continue end
			local a = q.at * m.spec.cell
			local d = Vector2.new(a.X - p.X, a.Z - p.Z).Magnitude - q.r * m.spec.cell * 0.9
			if d < best then best, id = d, q.id end
		end
		return id
	end
	local function buildScheme(m)
		field:ClearAllChildren() bits = {} dots = 0
		local id = m.c.id
		turret = nil
		if m.c.air then
			local z = TOP[id] or { m.c.len * 1.1, 0, 0 }
			local kf = 191 / z[1]
			Ui.img(field, "h_" .. id, 120, 95.5, 191, 191, { AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 2 })
			for k, q in m.c.mods do bits[q.id] = { glow(field, id, k, 120, 95.5, 191, 3) } end
			spot = function(_, p) return field, 120 + (p.X - z[2]) * kf, 95.5 + (p.Z - z[3]) * kf end
			return
		end
		local h, t = m.spec.parts[1].b, m.spec.parts[2].pivot.Z * S
		local half = h.nz / 2 * S
		local front = math.max(half, REACH[id] and REACH[id] - t or m.spec.muzzle and -m.spec.muzzle.Z * S or half)
		local kf = math.min(187 / (front + half), 9)
		local cx, cy = 120, 95.5 + (front - half) / 2 * kf
		local function at(p, name, x, z, w, hh, zi, pr) local q = pr or {} q.AnchorPoint = Vector2.new(0.5, 0.5) q.ZIndex = zi return Ui.img(p, name, x, z, w, hh, q) end
		local A, B = 34 * (WIDE[id] or 1), 42 * (WIDE[id] or 1)
		at(field, "h_" .. id, cx, cy, A * 300 / 512 * kf, A * kf, 2)
		-- ходовая: подсветка сбитой гусеницы или колёс
		for i, side in { "trackL", "trackR" } do
			local sx = i == 1 and -1 or 1
			local l = {}
			local W = WHEELS[id]
			if W then for j = 1, #W - 1 do table.insert(l, at(field, "m_wheel", cx + sx * W[#W] * S * kf, cy + W[j] * S * kf, 3.4 * S * kf, 11.5 * S * kf, 3, { ScaleType = Enum.ScaleType.Stretch })) end
			else l[1] = glow(field, id, #m.c.mods + i, cx, cy, A * kf, 3) end
			bits[side] = l
		end
		turret = Ui.box(field, cx, cy + t * kf, 0, 0, { ZIndex = 5 })
		at(turret, "t_" .. id, 0, 0, B * kf, B * kf, 5)
		spot = function(part, p) if part == "hull" then return field, cx + p.X * kf, cy + p.Z * kf elseif part == "turret" then return turret, p.X * kf, p.Z * kf end return nil, 0, 0 end
		for k, q in m.c.mods do
			local on = q.part ~= "hull"
			bits[q.id] = { on and glow(turret, id, k, 0, 0, B * kf, 6) or glow(field, id, k, cx, cy, A * kf, 3) }
			local g = q.crew and { "m_crew", 19 } or GLYPH[q.id]
			if not g then continue end
			local x, z = q.at.X * S * kf, q.at.Z * S * kf
			if m.c.kind == "wheel" and q.crew and q.part == "hull" and #m.c.mods > 5 then x *= 1.15 end
			local w = g[2] * (m.c.kind == "tank" and 1 or 1.1)
			local f = Ui.new("Frame", on and turret or field, { AnchorPoint = Vector2.new(0.5, 0.5), Position = on and U(x, z - t * kf) or U(cx + x, cy + z), Size = U(w + 7, w + 7), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = on and 7 or 6 })
			Ui.new("UICorner", f, { CornerRadius = UDim.new(1, 0) })
			local ic = Ui.img(f, g[1], 0, 0, 0, 0, { ZIndex = 2, AnchorPoint = Vector2.new(0.5, 0.5) }) ic.Position = UDim2.fromScale(0.5, 0.5) ic.Size = U(w, w)
		end
	end
	local function paint(m)
		-- новые пробоины: красная метка на своём месте, кусок обшивки желтеет, даже если внутри всё цело
		while m.marks and dots < #m.marks do
			dots += 1
			local r = m.marks[dots]
			local id = whose(m, r[1], r[2])
			if id and bits[id] then bits[id].holed = true bits[id].kick = os.clock() end
			local p, x, y = spot(r[1], r[2])
			if p and dots <= 60 then
				local f = Ui.new("Frame", p, { AnchorPoint = Vector2.new(0.5, 0.5), Position = U(x, y), Size = U(7, 7), BackgroundColor3 = C.red, BorderSizePixel = 0, ZIndex = 8 }) Ui.new("UICorner", f, { CornerRadius = UDim.new(1, 0) })
				local d = Ui.new("Frame", f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(3, 3), BackgroundColor3 = C3(20, 14, 12), BorderSizePixel = 0, ZIndex = 9 }) Ui.new("UICorner", d, { CornerRadius = UDim.new(1, 0) })
			end
		end
		for id, b in bits do
			local full = 100 for _, q in m.c.mods do if q.id == id then full = q.hp end end
			local v = m.mods[id] or full
			if b.v and v > b.v then b.holed = false end -- починили
			if b.v and v < b.v then b.kick = os.clock() end
			b.v = v
			local c = tone(v, full) or b.holed and C3(250, 206, 48) or nil
			local t = os.clock() - (b.kick or 0)
			for _, w in b do
				if typeof(w) ~= "Instance" then continue end
				if w.Name == "m_wheel" or WHEELS[m.c.id] and id:sub(1, 5) == "track" then w.ImageColor3 = c or C3(92, 94, 90) continue end
				w.Visible = c ~= nil
				if c then w.ImageColor3 = c w.ImageTransparency = t < 0.9 and 0.45 + 0.45 * math.cos(t * 21) or 0.08 end -- свежее попадание мигает
			end
		end
	end
	local function buildShells(m)
		for _, s in slots do s.b:Destroy() end
		slots = {}
		local all = {}
		local G = m.c.guns
		local p = D.group()
		if m.c.air then
			if D.hold == "main" and G[1].ammo[1] > 0 then table.insert(all, { g = 1, s = 1, sh = G[1].shells[1], key = Keys.label(p .. "fire"), name = G[1].name, pic = G[1].shells[1].r >= 0.9 and "sh_auto" or "sh_mg" }) end
			if D.seat == 1 then
				for k, g in Fly.list(m) do
					local s = G[g].shells[1]
					table.insert(all, { g = g, s = 1, sh = s, key = Keys.label(p .. k), n = k, name = G[g].name, pic = Ui.has("a_" .. (s.like or G[g].hang)) and "a_" .. (s.like or G[g].hang) or s.bomb and "sh_he" or s.rocket and "sh_heat" or "sh_atgm" })
				end
			end
		elseif D.hold == "main" then
			for i, s in G[1].shells do table.insert(all, { g = 1, s = i, sh = s, key = Keys.label(p .. (#G[1].shells == 1 and "fire" or i)), many = #G[1].shells > 1, name = #G[1].shells == 1 and G[1].name or SHORT[s.name] or s.name, pic = pic(G[1], s) }) end
			if G[2] then local s = D.second(m) table.insert(all, { g = 2, s = s, sh = G[2].shells[s], key = Keys.label(p .. "second"), name = G[2].name, pic = pic(G[2], G[2].shells[s]) }) end
		elseif D.hold == "mg" and G[3] then table.insert(all, { g = 3, s = 1, sh = G[3].shells[1], key = Keys.label(p .. "fire"), name = G[3].name, pic = pic(G[3], G[3].shells[1]) }) end
		if #all == 1 and not all[1].n then all[1].key = Keys.label(p .. "fire") end
		local w = math.min(126, math.floor(664 / math.max(#all, 1)) - 6)
		local x0 = 330 - (#all * (w + 6) - 6) / 2
		local long = false
		for i, q in all do
			q.b = Ui.plate(mid, "slot", x0 + (i - 1) * (w + 6), 80, w, 96, { button = true })
			Ui.img(q.b, q.pic, 18 * w / 126, 27, w - 36 * w / 126, 40, { ZIndex = 2 })
			q.count = Ui.text(q.b, "", w - 66, 11, 54, 21, { max = 19, right = true, z = 3, low = true })
			Ui.text(q.b, q.name, 12, 66, w - 24, 19, { max = 15, z = 3, color = C.dim })
			q.tag = Ui.tag(q.b, q.key, 10, 10, 20, { ZIndex = 3 })
			-- у выбранной ракеты и у выбранного снаряда написано, чем стрелять, у остальных чем выбрать
			if q.many or m.c.air and q.n then q.go = Ui.tag(q.b, Keys.label(p .. (q.many and "fire" or "second")), 10, 10, 20, { ZIndex = 3, Visible = false }) end
			long = long or math.max(q.tag.Size.X.Offset, q.go and q.go.Size.X.Offset or 0) > w - 62
			q.b.Activated:Connect(function() if q.n then D.pick(q.n) elseif q.g == 1 and #G[1].shells > 1 then D.pick(q.s) end end)
			slots[i] = q
		end
		if long then for _, q in slots do q.count.Position = U(w - 66, 47) end end -- длинное имя клавиши: числа опускаются к картинкам
	end

	-- итог попадания: журнал слева над схемой, новая строка снизу. Прицел остаётся чистым (просьба 1DEX1)
	local feed = Ui.hang(gui, 0, 1, 18, -324, 420, 130)
	Ui.new("UIListLayout", feed, { HorizontalAlignment = Enum.HorizontalAlignment.Left, VerticalAlignment = Enum.VerticalAlignment.Bottom, Padding = UDim.new(0, 1), SortOrder = Enum.SortOrder.LayoutOrder })
	local order, live = 0, {}
	local function say(text, color, big)
		order += 1
		local t = Ui.text(feed, text, 0, 0, 420, big and 30 or 24, { max = big and 27 or 21, color = color, heavy = big, left = true }) t.LayoutOrder = order
		table.insert(live, t)
		if #live > 4 then table.remove(live, 1):Destroy() end
		Ui.pop(t, 0.7)
		task.delay(2.4, function() local i = table.find(live, t) if i then table.remove(live, i) t:Destroy() end end)
	end
	Hud.say = say
	local WORD = { rico = { "Рикошет", C.dim }, no = { "Не пробил", C.dim }, pen = { "Пробитие", C.green }, arm = { "Подвеска взорвана", C.green } }
	D.onResult = function(res, info, dead)
		if WORD[res] then say(WORD[res][1], WORD[res][2], true) end
		if not dead or #(info or {}) < 5 then
			for _, id in info or {} do
				if Cat.ModName[id] then say(Cat.ModName[id] .. (id:find("track") and " сбита" or (id == "ammo" or id == "rack") and " горит" or id == "fuel" and " пробит" or " выбит"), C.amber) end
			end
		end
	end

	-- подсказка «сесть»
	local hint = Ui.dock(gui, 0.5, 1, 0, -92, 290, 63)
	Ui.plate(hint, "feed", 0, 0, 290, 63)
	Ui.live(hint, "use", 24, 18, 27, { ZIndex = 2 })
	local ht = Ui.text(hint, "", 68, 17, 200, 29, { max = 21, left = true, z = 2 })
	hint.Visible = false
	-- ремонт
	local fix = Ui.under(gui, 106, 320, 96)
	Ui.plate(fix, "feed", 15, 0, 290, 63)
	local ft = Ui.text(fix, "", 36, 17, 248, 29, { max = 21, z = 2 })
	local _, setFix = Ui.bar(fix, 15, 68, 290, 21)
	fix.Visible = false

	-- глазами лётчика и в прицеле вертолёта свой зелёный прицел (MachineCabHud), плашки не нужны
	function Hud.quiet() local m = D.mac return m ~= nil and m.c.air and (Cab.inside() or D.sight and m.c.kind == "heli") or false end
	local lastSeat, wasQuiet = nil, false
	local function refresh()
		local m = D.mac
		hint.Visible = not m and D.near ~= nil and not game.Players.LocalPlayer:GetAttribute("Shop") -- в открытом магазине не нужна
		if hint.Visible then ht.Text = Ui.up("Сесть: " .. D.near.c.name) end
		local quiet = Hud.quiet()
		mid.Visible, left.Visible = m ~= nil, m ~= nil and not quiet -- иконки оружия остаются и под зелёным прицелом
		if not m then shown, lastSeat = nil, nil aim.Visible, ring.Visible = false, false return end
		aim.Visible = D.hold ~= nil and not quiet ring.Visible = D.hold ~= nil
		if shown ~= m then shown = m title.Text = Ui.up(m.c.name) buildScheme(m) lastSeat = nil end
		local seat = (D.seat or 0) .. (D.hold or "") .. (m and D.hold == "main" and not m.c.air and D.second(m) or "")
		if lastSeat ~= seat then lastSeat = seat buildShells(m) showRole(m) roleAt = os.clock() end
		for _, q in slots do
			local n = m.ammo[q.g][q.s] or 0
			q.count.Text = tostring(n)
			q.count.TextColor3 = n > 0 and C.bone or C.red
			if m.c.air then local on = q.n ~= nil and q.g == Fly.weapon Ui.set(q.b, on and "slotOn" or "slot") if q.go then q.go.Visible, q.tag.Visible = on, not on end continue end
			local on = q.g == 1 and q.s == D.shell and #m.c.guns[1].shells > 1
			Ui.set(q.b, n > 0 and on and "slotOn" or "slot")
			if q.go then q.go.Visible, q.tag.Visible = on, not on end
		end
	end
	D.Changed:Connect(refresh)
	game.Players.LocalPlayer:GetAttributeChangedSignal("Shop"):Connect(refresh)
	Keys.changed:Connect(function() lastSeat = nil refresh() end) -- поменял клавишу в настройках: подписи на плашках новые сразу
	refresh()
	local acc = 0
	Run:BindToRenderStep("machineHud", Enum.RenderPriority.Camera.Value + 4, function(dt)
		local m = D.mac
		if Hud.quiet() ~= wasQuiet then wasQuiet = not wasQuiet refresh() end
		opt.Visible = m ~= nil and D.sight and not (m.c.lob and D.hold == "main") and m.c.kind ~= "heli" and not (m.c.kind == "plane" and not (Fly.mark and m.c.guns[Fly.weapon] and m.c.guns[Fly.weapon].shells[1].bomb))
		left.Visible = m ~= nil and not wasQuiet and not opt.Visible -- в снайперском прицеле схемы и названия нет
		-- схема стоит так, как техника повёрнута к взгляду: верх это куда смотрит игрок
		if m then
			local nose, look = m.cf.LookVector, cam.CFrame.LookVector
			field.Rotation = math.deg(math.atan2(nose.X, -nose.Z) - math.atan2(look.X, -look.Z))
		end
		local fx = D.fixing
		fix.Visible = fx ~= nil and os.clock() - fx.t < 1.4
		if fix.Visible then ft.Text = Ui.up("Чиним: " .. (Cat.ModName[fx.id] or "")) setFix(fx.k, C.green) end
		if not m then timer.Visible = false pip.Visible = false return end
		local gx, gy
		if D.gun and D.hold then
			local p, on = cam:WorldToViewportPoint(D.gun)
			if on and wasQuiet then local s = cam.ViewportSize on = math.abs(p.X - s.X / 2) + math.abs(p.Y - s.Y / 2) > 16 end -- в зелёном прицеле кольцо видно, только пока пушка догоняет
			ring.Visible = on
			ring.Position = U(p.X, p.Y)
			if on then gx, gy = p.X, p.Y end
			local ready = not D.reload or os.clock() - D.reload.t >= D.reload.T
			ring.ImageColor3 = (D.off or 0) > 0.04 and C.amber or ready and C.bone or C.dim
			if Aim.at and D.sight and m.c.lob and D.hold == "main" then -- вид сверху: место занимает круг разброса, перезарядка стоит справа от него
				ring.Visible = false
				gx, gy = cam.ViewportSize.X / 2 + (Aim.px or 60) / 2 + 58, cam.ViewportSize.Y / 2
			end
		end
		reload(m, gx, gy)
		if pip.Visible and gx then pip.Position = U(gx, gy) end
		acc += dt
		if acc < 0.06 then return end
		acc = 0
		local q = D.hold == "main" and not m.c.air and not m.c.lob and D.meet
		local on = q and gx ~= nil and q.m.side ~= m.side and not q.m.dead and not q.m.c.air and q.h.part ~= "arm" and not q.sh.seek
		pip.Visible = on == true
		if on then
			pip.BackgroundColor3 = PIP[Mech.guess(q.m.spec, q.m.c, q.h, Mech.bases(q.m.spec, MW.pose(q.m))[q.h.part], q.dir, q.sh, q.dist, q.m.grids and q.m.grids[q.h.part], q.m.bare)]
		end
		role.Visible = #live == 0 and os.clock() - roleAt < 7
		local w = m.c.guns[1]
		speed.Text = math.floor(math.abs(m.v) * (m.c.air and Air.KMH or 1) + 0.5) .. " км/ч"
		if m.c.air and Fly.mac == m then speed.Text = "" end
		if opt.Visible then local d = D.aim and (D.aim - cam.CFrame.Position).Magnitude or 1e5 meter.Text = d < 7500 and math.floor(d / 3.57 + 0.5) .. " м" or ""
			local sh = w.shells[D.shell or 1] or w.shells[1] meter.TextColor3 = sh.max and d > sh.max * 3.57 and C.red or C3(255, 196, 84) end -- красным: снаряд туда не долетит
		for _, q in slots do if q.sh.kind == "mg" or w.mg then local n = tostring(m.ammo[q.g][q.s] or 0) if q.count.Text ~= n then q.count.Text = n end end end
		if turret then turret.Rotation = -math.deg(m.yaw) end
		fire.Visible = m.onFire == true and os.clock() % 0.8 < 0.55
		paint(m)
	end)
end
return Hud
