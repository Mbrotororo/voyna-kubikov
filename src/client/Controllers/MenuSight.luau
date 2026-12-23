-- Холст для своего прицела: рисуешь по точкам любым цветом, сразу видно, как выйдет в игре. Открывается клавишей B.
-- Рисовать можно до покупки, надеть только после: товар sight из Goods.
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local MP = game:GetService("MarketplaceService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Sight = require(RS.Shared.Sight)
local Goods = require(RS.Shared.Goods) :: any
local Ui = require(script.Parent.Ui)
local Gun = require(script.Parent.Gun)
local Keys = require(script.Parent.UiKeys)
local Menu = { order = 70, open = false }
local C, U, C3 = Ui.C, UDim2.fromOffset, Color3.fromRGB
local N = Sight.N
local Q = 15 -- клетка на холсте
local SWATCH = { C3(255, 255, 255), C3(20, 20, 20), C3(236, 52, 40), C3(255, 140, 30), C3(255, 220, 50), C3(90, 220, 70), C3(40, 200, 180), C3(60, 150, 255), C3(70, 70, 230), C3(170, 80, 240), C3(255, 90, 190), C3(150, 100, 60) }

function Menu.start()
	local gui = Ui.gui("Свой прицел", 20) gui.Enabled = false
	-- сцена позади затемняется и ловит щелчки, чтобы не стрелять; Modal отпускает мышь
	local back = Ui.new("TextButton", gui, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = C3(0, 0, 0), BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, Modal = true })
	local win = Ui.dock(gui, 0.5, 0.5, 0, 0, 960, 620)
	Ui.plate(win, "big", 0, 0, 960, 620, { button = true })
	Ui.text(win, "Свой прицел", 52, 44, 420, 38, { max = 32, left = true, heavy = true, z = 2 })

	local pic = Sight.blank()
	local undo: { any } = {}
	local color, tool, mirror = SWATCH[3], "pen", true
	-- холст
	local pad = Ui.new("TextButton", win, { Position = U(48, 96), Size = U(N * Q, N * Q), BackgroundColor3 = C3(120, 122, 116), BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
	Ui.new("UIStroke", pad, { Thickness = 2, Color = C.ink, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
	local cell = table.create(N * N)
	local mid = (N - 1) / 2
	local function bare(x, y) local on = (x + y) % 2 == 0 if x == mid or y == mid then return on and C3(150, 152, 142) or C3(142, 144, 135) end return on and C3(122, 124, 118) or C3(112, 114, 108) end
	for y = 0, N - 1 do for x = 0, N - 1 do cell[y * N + x + 1] = Ui.new("Frame", pad, { Position = U(x * Q, y * Q), Size = U(Q, Q), BorderSizePixel = 0, BackgroundColor3 = bare(x, y), ZIndex = 3 }) end end
	-- примерка на песке и в тени
	local tryOn = {}
	for i, q in { { 828, 190, C3(196, 172, 128) }, { 828, 258, C3(66, 74, 60) } } do
		tryOn[i] = Ui.box(win, q[1], q[2], 84, 62, { BackgroundTransparency = 0, BackgroundColor3 = q[3], ClipsDescendants = true, ZIndex = 2 })
		Ui.new("UIStroke", tryOn[i], { Thickness = 2, Color = C.ink })
	end
	local dirty = false
	local function show() dirty = true end
	local function paintAll() for i = 1, N * N do local x, y = (i - 1) % N, (i - 1) // N cell[i].BackgroundColor3 = pic.cells[i] or bare(x, y) end show() end
	local function keep() table.insert(undo, table.clone(pic.cells)) if #undo > 40 then table.remove(undo, 1) end end
	local function put(x, y, c)
		if x < 0 or y < 0 or x >= N or y >= N then return end
		local i = y * N + x + 1
		if pic.cells[i] == c then return end
		pic.cells[i] = c cell[i].BackgroundColor3 = c or bare(x, y) show()
	end
	local function dab(x, y)
		local c = tool == "pen" and color or nil
		put(x, y, c)
		if mirror then put(N - 1 - x, y, c) put(x, N - 1 - y, c) put(N - 1 - x, N - 1 - y, c) end
	end
	local function flood(x, y)
		local from = pic.cells[y * N + x + 1]
		if from == color then return end
		local q = { { x, y } }
		while #q > 0 do
			local p = table.remove(q)
			local a, b = p[1], p[2]
			if a < 0 or b < 0 or a >= N or b >= N or pic.cells[b * N + a + 1] ~= from then continue end
			put(a, b, color)
			for _, d in { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } } do table.insert(q, { a + d[1], b + d[2] }) end
		end
	end
	local drag, lx, ly = nil, 0, 0
	local function at(pos) local p, s = pad.AbsolutePosition, pad.AbsoluteSize.X / N return math.floor((pos.X - p.X) / s), math.floor((pos.Y - p.Y) / s) end
	local function line(x, y) local n = math.max(math.abs(x - lx), math.abs(y - ly), 1) for i = 1, n do dab(math.round(lx + (x - lx) * i / n), math.round(ly + (y - ly) * i / n)) end lx, ly = x, y end
	local function press(i)
		if i.UserInputType ~= Enum.UserInputType.MouseButton1 and i.UserInputType ~= Enum.UserInputType.Touch then return end
		keep()
		local x, y = at(i.Position)
		if tool == "fill" then flood(x, y) return end
		drag, lx, ly = i, x, y dab(x, y)
	end
	pad.InputBegan:Connect(press)
	-- палитра: оттенок вбок, насыщенность вниз, яркость отдельной полосой
	local hue, sat, val = 0, 1, 1
	local square = Ui.new("TextButton", win, { Position = U(540, 96), Size = U(236, 156), BackgroundColor3 = C.white, BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
	local keys = {} for i = 0, 6 do keys[i + 1] = ColorSequenceKeypoint.new(i / 6, Color3.fromHSV(i / 6 % 1, 1, 1)) end
	Ui.new("UIGradient", square, { Color = ColorSequence.new(keys) }) Ui.new("UIStroke", square, { Thickness = 2, Color = C.ink, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
	local white = Ui.new("Frame", square, { Size = UDim2.fromScale(1, 1), BorderSizePixel = 0, BackgroundColor3 = C.white, ZIndex = 3 })
	Ui.new("UIGradient", white, { Rotation = 90, Transparency = NumberSequence.new(1, 0) })
	local dot = Ui.new("Frame", square, { AnchorPoint = Vector2.new(0.5, 0.5), Size = U(12, 12), BackgroundTransparency = 1, ZIndex = 4 }) Ui.new("UICorner", dot, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", dot, { Thickness = 2, Color = C.ink })
	local strip = Ui.new("TextButton", win, { Position = U(788, 96), Size = U(26, 156), BackgroundColor3 = C.white, BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
	local sg = Ui.new("UIGradient", strip, { Rotation = 90 }) Ui.new("UIStroke", strip, { Thickness = 2, Color = C.ink, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
	local knob = Ui.new("Frame", strip, { AnchorPoint = Vector2.new(0.5, 0.5), Size = U(34, 6), BackgroundColor3 = C.bone, BorderSizePixel = 0, ZIndex = 3 }) Ui.new("UIStroke", knob, { Thickness = 1.5, Color = C.ink })
	local now = Ui.box(win, 828, 96, 84, 84, { BackgroundTransparency = 0, ZIndex = 2 }) Ui.new("UIStroke", now, { Thickness = 2, Color = C.ink })
	local function tint()
		now.BackgroundColor3 = color
		dot.Position = UDim2.fromScale(hue, 1 - sat) knob.Position = UDim2.fromScale(0.5, 1 - val)
		sg.Color = ColorSequence.new(Color3.fromHSV(hue, sat, 1), C3(0, 0, 0))
	end
	local setTool
	local function choose(c) color = c hue, sat, val = c:ToHSV() tint() if tool == "rub" then setTool("pen") end end
	local grab = nil
	local function pull(pos)
		if grab == "sq" then local p, s = square.AbsolutePosition, square.AbsoluteSize hue = math.clamp((pos.X - p.X) / s.X, 0, 0.999) sat = 1 - math.clamp((pos.Y - p.Y) / s.Y, 0, 1)
		else local p, s = strip.AbsolutePosition, strip.AbsoluteSize val = 1 - math.clamp((pos.Y - p.Y) / s.Y, 0, 1) end
		color = Color3.fromHSV(hue, sat, val) tint() if tool == "rub" then setTool("pen") end
	end
	local function grabOn(f, id) f.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then grab = id pull(i.Position) end end) end
	grabOn(square, "sq") grabOn(strip, "st")
	UIS.InputChanged:Connect(function(i)
		if not Menu.open or i.UserInputType ~= Enum.UserInputType.MouseMovement and i.UserInputType ~= Enum.UserInputType.Touch then return end
		if grab then pull(i.Position) elseif drag then line(at(i.Position)) end
	end)
	UIS.InputEnded:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then drag, grab = nil, nil end end)
	for i, c in SWATCH do
		local b = Ui.new("TextButton", win, { Position = U(540 + (i - 1) % 6 * 46.6, 266 + (i - 1) // 6 * 30), Size = U(40, 24), BackgroundColor3 = c, BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
		Ui.new("UIStroke", b, { Thickness = 1.5, Color = C.ink, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
		b.Activated:Connect(function() choose(c) end)
	end
	-- инструменты
	local tb = {}
	function setTool(t) tool = t for id, q in tb do q(id == t) end end
	local W, H = 182, 41.5
	local function btn(s, col, row, fn, on) return Ui.button(win, s, 540 + col * 190, 338 + row * 47, W, H, fn, on) end
	for i, q in { { "Кисть", "pen", 0, 0 }, { "Ластик", "rub", 1, 0 }, { "Заливка", "fill", 0, 1 } } do local _, _, set = btn(q[1], q[3], q[4], function() setTool(q[2]) end, i == 1) tb[q[2]] = set end
	local setMirror
	local _
	_, _, setMirror = btn("Зеркало", 1, 1, function() mirror = not mirror setMirror(mirror) end, true)
	btn("Отменить", 0, 2, function() local u = table.remove(undo) if u then pic.cells = u paintAll() end end)
	btn("Очистить", 1, 2, function() keep() pic.cells = {} paintAll() end)
	local sizeB, sizeT
	sizeB, sizeT = btn("Размер 2", 0, 3, function() pic.size = pic.size % 3 + 1 sizeT.Text = Ui.up("Размер " .. pic.size) show() end)
	btn("Обычный", 1, 3, function() RS.Shop:FireServer("sight", nil) Menu.show(false) end)
	-- надеть или купить
	local g = Goods.sight
	local saveB, saveT, setSave = Ui.button(win, "", 540, 530, 372, 41.5, function()
		if me:GetAttribute("own_sight") then RS.Shop:FireServer("sight", Sight.pack(pic)) Menu.show(false)
		elseif g.pass > 0 then MP:PromptGamePassPurchase(me, g.pass)
		elseif Run:IsStudio() then RS.Shop:FireServer("try", "sight") end
	end, true)
	saveB.Size = U(372, 41.5)
	local function own() saveT.Text = Ui.up(me:GetAttribute("own_sight") and "Надеть прицел" or (g.pass > 0 or Run:IsStudio()) and "Купить за " .. g.price .. " робуксов" or "Скоро в продаже") end
	me:GetAttributeChangedSignal("own_sight"):Connect(own) own()
	local cx = Ui.plate(win, "tag", 872, 44, 46, 36, { button = true, ZIndex = 2 })
	Ui.text(cx, "X", 8, 6, 30, 24, { max = 20, line = 0, z = 3 })
	cx.Activated:Connect(function() Menu.show(false) end)

	local function reload()
		local p = Sight.read(me:GetAttribute("sight"))
		if p then pic = p
		elseif next(pic.cells) == nil then -- для начала простой крест с точкой
			for i = 4, 9 do for _, d in { { i, 0 }, { -i, 0 }, { 0, i }, { 0, -i } } do pic.cells[(mid + d[2]) * N + mid + d[1] + 1] = SWATCH[3] end end
			pic.cells[mid * N + mid + 1] = SWATCH[1]
		end
		undo = {} sizeT.Text = Ui.up("Размер " .. pic.size) paintAll()
	end
	function Menu.show(on)
		if on == Menu.open then return end
		Menu.open = on gui.Enabled = on drag, grab = nil, nil
		Gun.press(false) Gun.setAim(false)
		if on then reload() Ui.pop(win, 0.94) end
	end
	Run.Heartbeat:Connect(function()
		if not dirty or not Menu.open then return end
		dirty = false
		for _, f in tryOn do f:ClearAllChildren() Ui.new("UIStroke", f, { Thickness = 2, Color = C.ink }) Sight.draw(f, pic, pic.size, 3) end
	end)
	choose(color)
	UIS.InputBegan:Connect(function(i, gp)
		if Keys.is(i, "sight") and not Keys.open and (Menu.open or not Keys.lost(i, gp) and not Gun.off) then Menu.show(not Menu.open) end
	end)
	Menu.test = function(cmd, a, b, c) if cmd == "dab" then dab(a, b) elseif cmd == "color" then choose(a) elseif cmd == "pack" then return Sight.pack(pic) elseif cmd == "fill" then flood(a, b) elseif cmd == "pad" then return pad.AbsolutePosition, pad.AbsoluteSize end return nil end
	-- кнопка на экране бойца
	local open = Ui.new("ScreenGui", me.PlayerGui, { Name = "Кнопка прицела", ResetOnSpawn = false, DisplayOrder = 5, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling })
	local ob = Ui.hang(open, 1, 0, -14, 438, 196, 44.6)
	local b = Ui.button(ob, "Свой прицел", 0, 0, 196, 44.6, function() Menu.show(true) end)
	b:FindFirstChildOfClass("TextLabel").Size = U(120, 30) b:FindFirstChildOfClass("TextLabel").Position = U(56, 7)
	Ui.live(b, "sight", 24, 11, 22, { ZIndex = 2 })
	Run.Heartbeat:Connect(function() open.Enabled = not Menu.open and not Gun.away() end)
end
return Menu
