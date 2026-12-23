-- Приборы лётчика: нос и точка мыши, захват с метрами, упреждение, место падения бомб, скорость, высота, тяга, ловушки, тревога о ракете, сирена ядерной.
-- Имя машины, схему с модулями и ячейки оружия рисует MachineHud.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Air = require(RS.Shared.Air)
local Ground = require(RS.Shared.Ground)
local Ui = require(script.Parent.Ui)
local D = require(script.Parent.MachineDrive)
local F = require(script.Parent.MachineFly)
local MW = require(script.Parent.MachineWorld)
local Cab = require(script.Parent.MachineCab)
local Hud = { order = 62 }
local C, U = Ui.C, UDim2.fromOffset
local C3 = Color3.fromRGB
local cam = workspace.CurrentCamera
local MARK = C3(150, 214, 120)

function Hud.start()
	local gui = Ui.gui("Приборы лётчика", 7)
	local marks = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	-- круг из рамки, уголки захвата
	local function ring(r, th, color, fill)
		local f = Ui.new("Frame", marks, { AnchorPoint = Vector2.new(0.5, 0.5), Size = U(r * 2, r * 2), BackgroundTransparency = fill and 0 or 1, BackgroundColor3 = color, BorderSizePixel = 0, Visible = false })
		Ui.new("UICorner", f, { CornerRadius = UDim.new(1, 0) })
		local s = Ui.new("UIStroke", f, { Thickness = th, Color = fill and C.ink or color, Transparency = fill and 0.3 or 0 })
		return f, s
	end
	local function line(p, x, y, w, h, color) return Ui.new("Frame", p, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), BackgroundColor3 = color, BorderSizePixel = 0 }) end
	local nose = ring(5, 2, MARK)
	line(nose, -15, 0, 14, 2, MARK) line(nose, 15, 0, 14, 2, MARK) line(nose, 0, -12, 2, 8, MARK)
	local aim, aimS = ring(15, 1.6, C.bone)
	local lead = ring(9, 2, C.amber) line(lead, 0, 0, 3, 3, C.amber)
	local bomb = ring(13, 2, MARK) line(bomb, 0, 0, 4, 4, MARK) line(bomb, 0, -20, 2, 12, MARK)
	-- захват, как в War Thunder: большой круг это поле зрения головки ракеты. Цель внутри: круг стягивается на неё и мигает, поймал: красный с рисками
	local seekC, seekS = ring(80, 1.5, C.bone) seekS.Transparency = 0.45
	local box, boxS = ring(26, 2, C.amber)
	local spin = Ui.new("Frame", box, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	local edge = {}
	for i = 0, 3 do
		local a = i * math.pi / 2 + math.pi / 4
		table.insert(edge, Ui.new("Frame", spin, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + math.cos(a) * 0.5, 0.5 + math.sin(a) * 0.5), Size = U(12, 2.5), Rotation = math.deg(a), BackgroundColor3 = C.red, BorderSizePixel = 0 }))
	end
	local far = Ui.text(box, "", 0, 0, 150, 22, { max = 18, low = true }) far.AnchorPoint = Vector2.new(0.5, 0) far.Position = UDim2.new(0.5, 0, 1, 5)
	local function put(f, p)
		if not p then f.Visible = false return end
		local v, on = cam:WorldToViewportPoint(p)
		f.Visible = on
		f.Position = U(v.X, v.Y)
	end
	-- панель справа внизу
	local dock = Ui.dock(gui, 1, 1, -14, -14, 284, 176)
	Ui.plate(dock, "status", 0, 0, 284, 176)
	local row = {}
	for i, n in { "Скорость", "Высота", "Тяга", "Ловушки" } do
		local y = 23 + (i - 1) * 32
		Ui.text(dock, n, 28, y + 3, 96, 24, { max = 18, left = true, color = C.dim, z = 2 })
		if i == 3 then local _, set = Ui.bar(dock, 128, y + 5, 128, 20, { ZIndex = 2 }) row[i] = set
		else row[i] = Ui.text(dock, "", 128, y + 1, 128, 28, { max = 23, right = true, low = true, z = 2 }) end
	end
	local tagX = {} for _, g in { "p_", "h_" } do tagX[g] = Ui.box(dock, 0, 0, 1, 1, { ZIndex = 2 }) Ui.live(tagX[g], g .. "flare", 128, 122, 22, { ZIndex = 2 }) end
	-- сверху: тревога и подсказки
	local top = Ui.dock(gui, 0.5, 0, 0, 104, 460, 140)
	local alarm = Ui.plate(top, "feed", 75, 0, 310, 58)
	local alarmT = Ui.text(alarm, "", 22, 14, 266, 30, { max = 25, heavy = true, color = C.red, z = 2 })
	local help = Ui.text(top, "", 0, 64, 460, 30, { max = 23, color = C.amber })
	local note = Ui.text(gui, "", 0, 0, 420, 30, { max = 24, color = C.amber, heavy = true }) note.AnchorPoint = Vector2.new(0.5, 0.5) note.Position = UDim2.new(0.5, 0, 0.5, -86)
	-- прыжок: полоса, пока держим E
	local jump = Ui.dock(gui, 0.5, 0.5, 0, 120, 260, 54)
	Ui.text(jump, "Прыжок", 0, 0, 260, 26, { max = 21 })
	local _, setJump = Ui.bar(jump, 20, 30, 220, 20)
	jump.Visible = false
	-- сирена: видна всем, и пешим тоже
	local siren = Ui.dock(gui, 0.5, 0, 0, 104, 420, 64)
	Ui.plate(siren, "feed", 0, 0, 420, 64)
	local sirenT = Ui.text(siren, "", 28, 17, 364, 30, { max = 26, heavy = true, color = C.red, z = 2 })
	siren.Visible = false
	local sirenAt = 0
	MW.onSiren = function(t) sirenAt = os.clock() + t siren.Visible = true end
	siren:GetPropertyChangedSignal("Visible"):Connect(function() top.Position = UDim2.new(0.5, 0, 0, siren.Visible and 176 or 104) end) -- тревога встаёт под сирену

	local acc, stage = 0, 0
	Run:BindToRenderStep("airHud", Enum.RenderPriority.Camera.Value + 5, function(dt)
		if siren.Visible then
			local left = sirenAt - os.clock()
			sirenT.Text = Ui.up("Ядерный удар через ") .. math.max(math.ceil(left), 0)
			sirenT.TextTransparency = os.clock() % 0.7 < 0.5 and 0 or 0.55
			if left < -0.2 then siren.Visible = false end
		end
		local m = F.mac
		local s = F.st
		local on = m ~= nil and s ~= nil and not m.dead
		jump.Visible = D.eject ~= nil
		if D.eject then setJump(math.clamp((os.clock() - D.eject) / 0.9, 0, 1), C.amber) end
		local cab = Cab.inside()
		dock.Visible, marks.Visible, top.Visible = on and not cab and not (D.sight and m.c.kind == "heli"), on, on
		top.Position = UDim2.new(0.5, 0, 0, (cab or D.sight) and on and m.c.kind == "heli" and 136 * (cam.ViewportSize.Y / 760) or 92) -- ниже ленты курса
		if on then local g = m.c.kind == "plane" tagX.p_.Visible, tagX.h_.Visible = g, not g end
		local q = F.say
		note.Visible = on and q ~= nil and os.clock() - q.t < 1.6
		if note.Visible then note.Text = Ui.up(q.s) end
		if not on then return end
		local plane = m.c.kind == "plane"
		local tone = cab and Color3.fromRGB(98, 255, 122) or C.bone -- глазами лётчика всё зелёное
		if aimS.Color ~= tone then aimS.Color = tone seekS.Color = tone end
		put(nose, plane and not cab and F.nose or nil)
		aim.Visible = plane and not (D.sight and F.mark ~= nil)
		aim.Position = UDim2.fromScale(0.5, 0.5)
		if F.way then put(aim, F.way) end -- глазами лётчика голова смотрит не точно туда, куда ведёт мышь
		local eyeAt = aim.Position
		put(lead, F.lead) put(bomb, F.mark)
		local l = F.lock
		seekC.Visible = F.cone ~= nil and not (l and l.on)
		if F.cone then
			local q = math.tan(math.acos(F.cone)) / math.tan(math.rad(cam.FieldOfView / 2)) * cam.ViewportSize.Y
			seekC.Size = U(q, q) seekC.Position = eyeAt
		end
		if l then
			local p = l.m.cf.Position + Vector3.new(0, l.m.c.mid or 4, 0)
			put(box, p)
			local k = math.clamp(l.t / l.T, 0, 1)
			k = 1 - (1 - k) ^ 2
			local big = seekC.Size.X.Offset
			local z = l.on and 44 or big + (44 - big) * k
			box.Size = U(z, z)
			if box.Visible and not l.on then local c0, v = F.way and Vector2.new(eyeAt.X.Offset, eyeAt.Y.Offset) or cam.ViewportSize / 2, box.Position box.Position = U(c0.X * (1 - k) + v.X.Offset * k, c0.Y * (1 - k) + v.Y.Offset * k) end
			local c = l.on and C.red or C.amber
			boxS.Color = c boxS.Thickness = l.on and 2.6 or 1.8
			boxS.Transparency = l.on and 0 or os.clock() % 0.22 < 0.12 and 0 or 0.55
			spin.Visible = l.on == true
			if l.on then spin.Rotation = os.clock() * 70 % 360 end
			far.Text = math.floor((l.d or 0) / 3.57 + 0.5) .. " м" far.TextColor3 = c
		else box.Visible = false end
		acc += dt
		if acc < 0.06 then return end
		acc = 0
		local v = math.abs(s.v) * Air.KMH
		local h = math.max(m.cf.Y - Ground.height(m.cf.X, m.cf.Z), 0) / 3.57
		local slow = plane and not s.ground and v < m.c.stall * 1.08
		row[1].Text = math.floor(v + 0.5) .. " км/ч" row[1].TextColor3 = slow and C.red or C.bone
		row[2].Text = math.floor(h + 0.5) .. " м"
		local thr = plane and s.thr or s.spin
		row[3](thr, plane and m.c.burner and thr > 0.8 and C.amber or C.green)
		row[4].Text = tostring(m.fl or 0) row[4].TextColor3 = (m.fl or 0) > 0 and C.bone or C.red
		-- тревога важнее подсказок
		local danger = F.threat and "Ракета " .. math.floor(F.threat / 3.57 + 0.5) .. " м" or slow and "Мало скорости" or F.warn or nil
		alarm.Visible = danger ~= nil and (not F.threat or os.clock() % 0.4 < 0.28)
		if danger then alarmT.Text = Ui.up(danger) end
		local tip = ""
		if plane and s.ground then tip = s.thr < 0.3 and "Держи W: тяга" or v > m.c.stall * 0.9 and "Мышь вверх: взлёт" or ""
		elseif not plane and s.ground then tip = s.spin < 0.95 and "Винт раскручивается" or "Держи Shift: взлёт" end
		help.Text = Ui.up(tip)
	end)
end
return Hud
