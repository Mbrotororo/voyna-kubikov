-- Виджеты из деталей лего: кирпичи с пупырышками, кнопки, полосы, текст. Без плоских тёмных плашек.
-- Дизайн считаем для экрана 1280 на 760, Ui.fit подгоняет под любой другой.
local RS = game:GetService("ReplicatedStorage")
local Tween = game:GetService("TweenService")
local me = game:GetService("Players").LocalPlayer
local Icons = require(RS.Shared.Icons)
local Ui = {}
local C3 = Color3.fromRGB
local RUBIK = "rbxassetid://12187365977"
Ui.FONT = Font.new(RUBIK, Enum.FontWeight.ExtraBold)
Ui.TITLE = Font.new(RUBIK, Enum.FontWeight.Heavy)
local STUDS = "rbxassetid://108074478823512"
-- военная палитра деталей
Ui.C = { olive = C3(110, 128, 62), green = C3(86, 176, 62), sand = C3(214, 184, 122), steel = C3(124, 138, 152), plate = C3(74, 92, 60), red = C3(222, 62, 50), blue = C3(52, 128, 226), yellow = C3(250, 196, 48), orange = C3(240, 134, 40), white = C3(246, 244, 236), line = C3(22, 22, 26), grey = C3(150, 154, 150) }
local C = Ui.C

function Ui.new(class: string, parent: Instance?, props: any)
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	o.Parent = parent
	return o :: any
end
local new = Ui.new
local function corner(o, r) new("UICorner", o, { CornerRadius = UDim.new(0, r) }) end
local function dark(c: Color3, k: number?) return c:Lerp(Color3.new(0, 0, 0), k or 0.45) end

function Ui.gui(name: string, order: number, inset: boolean?)
	return new("ScreenGui", me:WaitForChild("PlayerGui"), { Name = name, ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = order, IgnoreGuiInset = inset ~= false })
end
-- масштаб под экран
local scales = {}
local function k() local v = workspace.CurrentCamera.ViewportSize return math.clamp(math.min(v.X / 1280, v.Y / 760), 0.5, 1.4) end
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function() for s in scales do s.Scale = k() end end)
function Ui.fit(f) local s = new("UIScale", f, { Scale = k(), Name = "Fit" }) scales[s] = true s.Destroying:Connect(function() scales[s] = nil end) return s end

-- пустой кадр
function Ui.box(parent, x, y, w, h, p: any?)
	local f = new("Frame", parent, { Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), BackgroundTransparency = 1 })
	for a, b in p or {} do f[a] = b end
	return f
end
-- кирпич: цветной верх с пупырышками, тёмный борт снизу, толстый контур. Отдаёт сам кирпич и верхнюю грань
function Ui.brick(parent, x, y, w, h, color, p: any?)
	p = p or {}
	local lip = p.lip or 6
	local b = new(p.button and "TextButton" or "Frame", parent, { Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), BackgroundColor3 = dark(color), ZIndex = p.z or 1, BorderSizePixel = 0, Name = p.name or "Brick" })
	if p.button then b.Text = "" b.AutoButtonColor = false end
	if p.anchor then b.AnchorPoint = p.anchor end
	if p.pos then b.Position = p.pos end
	corner(b, p.r or 6)
	new("UIStroke", b, { Thickness = p.line or 3, Color = C.line, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
	local f = new("Frame", b, { Name = "Face", Size = UDim2.new(1, 0, 1, -lip), BackgroundColor3 = color, BorderSizePixel = 0, ZIndex = p.z or 1 })
	corner(f, p.r or 6)
	local st = p.stud or 22
	if st > 0 then
		local s = new("ImageLabel", f, { Name = "Studs", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Image = STUDS, ImageTransparency = p.studs or 0.3, ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(st * 4, st * 4), ZIndex = p.z or 1 })
		corner(s, p.r or 6)
	end
	return b, f
end
function Ui.paint(b, color) b.BackgroundColor3 = dark(color) b.Face.BackgroundColor3 = color end

-- текст с контуром, всегда помещается в свою рамку
function Ui.text(parent, text, x, y, w, h, p: any?)
	p = p or {}
	local t = new("TextLabel", parent, { BackgroundTransparency = 1, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), Text = text, FontFace = p.title and Ui.TITLE or Ui.FONT, TextColor3 = p.color or C.white, TextScaled = true, TextXAlignment = p.left and Enum.TextXAlignment.Left or p.right and Enum.TextXAlignment.Right or Enum.TextXAlignment.Center, ZIndex = p.z or 3, TextWrapped = p.wrap or false, Name = p.name or "Text" })
	if p.pos then t.Position = p.pos end
	if p.size then t.Size = p.size end
	if p.anchor then t.AnchorPoint = p.anchor end
	new("UITextSizeConstraint", t, { MaxTextSize = p.max or 24, MinTextSize = 6 })
	new("UIStroke", t, { Thickness = p.line or 2.4, Color = C.line, LineJoinMode = Enum.LineJoinMode.Round })
	return t
end
function Ui.icon(parent, name, x, y, w, h, p: any?)
	p = p or {}
	local i = new("ImageLabel", parent, { BackgroundTransparency = 1, Image = Icons.get(name), Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ScaleType = Enum.ScaleType.Fit, ZIndex = p.z or 3, Name = "Icon" })
	for a, b in p.set or {} do i[a] = b end
	return i
end
function Ui.pop(o, from: number?)
	local s = o:FindFirstChild("Pop") or new("UIScale", o, { Name = "Pop" })
	s.Scale = from or 0.8
	Tween:Create(s, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end
-- кнопка: утапливается при нажатии
function Ui.button(parent, x, y, w, h, color, p: any)
	p.button = true
	local b, f = Ui.brick(parent, x, y, w, h, color, p)
	local z = (p.z or 1) + 1
	local tx = 10
	if p.icon then local s = h - (p.lip or 6) - 10 local iw = p.iconW or s Ui.icon(f, p.icon, p.text and 8 or (w - iw) / 2, 5, iw, s, { z = z }) tx = iw + 14 end
	if p.text then f:SetAttribute("tx", tx) Ui.text(f, p.text, tx, 4, w - tx - 10, h - (p.lip or 6) - 8, { max = p.max or 24, title = true, z = z, name = "Label" }) end
	b.MouseButton1Down:Connect(function() f.Position = UDim2.fromOffset(0, 4) end)
	b.MouseButton1Up:Connect(function() f.Position = UDim2.new() end)
	b.MouseLeave:Connect(function() f.Position = UDim2.new() end)
	b.MouseEnter:Connect(function() f.BackgroundColor3 = b:GetAttribute("c") and b:GetAttribute("c"):Lerp(Color3.new(1, 1, 1), 0.14) or f.BackgroundColor3 end)
	if p.click then b.Activated:Connect(p.click) end
	return b, f
end
-- полоса из кубиков на зелёной плите: каждый кубик одна доля. Отдаёт плиту и set(0..1, цвет)
function Ui.bar(parent, x, y, n, cell, color, p: any?)
	p = p or {}
	local plate = Ui.brick(parent, x, y, n * cell + 6, cell + 11, p.plate or C.plate, { stud = cell / 2, studs = 0.45, lip = 5, r = 5, z = p.z or 1, anchor = p.anchor, pos = p.pos })
	local list, last, lc = {}, -1, nil
	for i = 1, n do list[i] = Ui.brick(plate, 3 + (i - 1) * cell, 2, cell, cell + 2, color, { stud = cell / 2, studs = 0.12, lip = 4, r = 3, line = 1.5, z = (p.z or 1) + 1 }) list[i].Visible = false end
	return plate, function(v, c)
		local q = v <= 0 and 0 or math.clamp(math.floor(v * n + 0.5), 1, n)
		if q ~= last then for i = 1, n do list[i].Visible = i <= q end last = q end
		if c and c ~= lc then lc = c for i = 1, n do Ui.paint(list[i], c) end end
	end
end
return Ui
