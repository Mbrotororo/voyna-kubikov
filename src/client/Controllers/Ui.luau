-- Экран в военном стиле: стальные плашки со снимков моделей (tools/icons), трафаретные надписи, полосы, кнопки.
-- Дизайн считаем для экрана 1280 на 760, Ui.fit подгоняет под любой другой.
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local Tween = game:GetService("TweenService")
local me = game:GetService("Players").LocalPlayer
local Art = require(RS.Shared.HudArt) :: any
local Ui = {}
local C3 = Color3.fromRGB
local FAMILY = "rbxasset://fonts/families/RobotoCondensed.json"
Ui.FONT = Font.new(FAMILY, Enum.FontWeight.Bold)
Ui.HEAVY = Font.new(FAMILY, Enum.FontWeight.Heavy)
Ui.C = { bone = C3(226, 222, 206), dim = C3(158, 160, 146), amber = C3(232, 164, 48), red = C3(214, 62, 44), green = C3(132, 172, 86), ink = C3(20, 22, 20), white = C3(255, 255, 255) }
local C = Ui.C
Ui.touch = UIS.TouchEnabled and not UIS.KeyboardEnabled -- телефон: левый низ занят джойстиком

function Ui.new(class: string, parent: Instance?, props: any)
	local o = Instance.new(class)
	for k, v in props do (o :: any)[k] = v end
	o.Parent = parent
	return o :: any
end
local new = Ui.new
function Ui.gui(name: string, order: number)
	return new("ScreenGui", me:WaitForChild("PlayerGui"), { Name = name, ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = order, IgnoreGuiInset = true })
end
-- масштаб под экран
local scales = {}
local function k() local v = workspace.CurrentCamera.ViewportSize return math.clamp(math.min(v.X / 1280, v.Y / 760), 0.4, 1.6) end
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function() for s, q in scales do s.Scale = k() * q end end)
function Ui.fit(f, mul: number?)
	local s = new("UIScale", f, { Scale = k() * (mul or 1), Name = "Fit" })
	scales[s] = mul or 1
	s.Destroying:Connect(function() scales[s] = nil end)
	return s
end
-- блок у края экрана: ax, ay какой угол (0, 0.5, 1), dx, dy отступ в сторону от края
function Ui.dock(gui, ax, ay, dx, dy, w, h)
	local f = new("Frame", gui, { AnchorPoint = Vector2.new(ax, ay), Position = UDim2.new(ax, dx, ay, dy), Size = UDim2.fromOffset(w, h), BackgroundTransparency = 1 })
	Ui.fit(f)
	return f
end
-- то же, но отступы растут вместе с экраном: для блоков, что стоят друг под другом
function Ui.hang(gui, ax, ay, dx, dy, w, h)
	local f = Ui.dock(gui, ax, ay, dx, dy, w, h)
	local function set() f.Position = UDim2.new(ax, dx * k(), ay, dy * k()) end
	set()
	local c = workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(set)
	f.Destroying:Connect(function() c:Disconnect() end)
	return f
end
-- блок посередине сверху под плашкой счёта. y: отступ. Ui.place меняет его. Появился ряд точек захвата: Ui.lower опускает все блоки сразу
local unders, low = {}, 0
local function put(f) f.Position = UDim2.new(0.5, 0, 0, (unders[f] + low) * k()) end
function Ui.under(gui, y, w, h)
	local f = Ui.dock(gui, 0.5, 0, 0, y, w, h)
	unders[f] = y put(f)
	f.Destroying:Connect(function() unders[f] = nil end)
	return f
end
function Ui.place(f, y: number) unders[f] = y put(f) end
function Ui.lower(px: number) if low ~= px then low = px for f in unders do put(f) end end end
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(function() for f in unders do put(f) end end)
function Ui.box(parent, x, y, w, h, p: any?)
	local f = new("Frame", parent, { Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), BackgroundTransparency = 1, BorderSizePixel = 0 })
	for a, b in p or {} do f[a] = b end
	return f
end
-- поле внутри рамки каждой плашки (доли ширины и высоты): слева, сверху, справа, снизу. За него ничего не выходит, проверяет tools/studio/uicheck.luau
Ui.INNER = { btn = { 0.1, 0.17, 0.9, 0.87 }, btnOn = { 0.1, 0.17, 0.9, 0.87 }, card = { 0.11, 0.09, 0.89, 0.91 }, feed = { 0.045, 0.19, 0.955, 0.84 }, slotw = { 0.075, 0.12, 0.925, 0.875 }, slotwOn = { 0.075, 0.12, 0.925, 0.875 }, slot = { 0.075, 0.12, 0.925, 0.875 }, slotOn = { 0.075, 0.12, 0.925, 0.875 }, gun = { 0.07, 0.16, 0.93, 0.85 }, status = { 0.065, 0.08, 0.93, 0.92 }, wide = { 0.045, 0.13, 0.955, 0.87 }, big = { 0.035, 0.04, 0.955, 0.96 }, tag = { 0.08, 0.08, 0.92, 0.92 }, tagOn = { 0.08, 0.08, 0.92, 0.92 }, tagw = { 0.05, 0.08, 0.95, 0.92 } }
function Ui.has(name: string): boolean return Art[name] ~= nil end
-- картинка из набора
function Ui.set(i, name: string)
	i:SetAttribute("art", name)
	local a = Art[name]
	if not a then i.Image = "" return i end
	i.Image = "rbxassetid://" .. string.format("%d", a[1])
	i.ImageRectOffset, i.ImageRectSize = Vector2.new(a[2], a[3]), Vector2.new(a[4], a[5])
	return i
end
function Ui.img(parent, name: string, x, y, w, h, p: any?)
	local i = new(p and p.button and "ImageButton" or "ImageLabel", parent, { BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ScaleType = p and p.plate and Enum.ScaleType.Stretch or Enum.ScaleType.Fit })
	for a, b in p or {} do if a ~= "plate" and a ~= "button" then i[a] = b end end
	if p and p.button then i.AutoButtonColor = false end
	return Ui.set(i, name)
end
function Ui.plate(parent, name, x, y, w, h, p: any?)
	local q = p or {} q.plate = true
	return Ui.img(parent, name, x, y, w, h, q)
end
-- большие буквы и для русского
function Ui.up(s: string): string
	local r = {}
	for _, c in utf8.codes(s) do table.insert(r, utf8.char(c >= 0x430 and c <= 0x44F and c - 32 or c == 0x451 and 0x401 or c >= 97 and c <= 122 and c - 32 or c)) end
	return table.concat(r)
end
-- надпись: сама уменьшается, если не влезает. p: max, left, right, color, heavy, low (не делать большими), z
function Ui.text(parent, s: string, x, y, w, h, p: any?)
	p = p or {}
	local t = new("TextLabel", parent, { BackgroundTransparency = 1, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), FontFace = p.heavy and Ui.HEAVY or Ui.FONT, Text = p.low and s or Ui.up(s), TextColor3 = p.color or C.bone, TextScaled = true,
		TextXAlignment = p.left and Enum.TextXAlignment.Left or p.right and Enum.TextXAlignment.Right or Enum.TextXAlignment.Center, ZIndex = p.z or 1 })
	new("UITextSizeConstraint", t, { MaxTextSize = p.max or 20, MinTextSize = 6 })
	if p.line ~= 0 then new("UIStroke", t, { Thickness = p.line or 1.2, Color = C.ink, Transparency = p.fade or 0.45 }) end
	return t
end
-- клавиша
function Ui.tag(parent, key: string, x, y, h, p: any?)
	local long = utf8.len(key) > 2
	local n = utf8.len(key)
	local w = h * (n > 7 and 1.05 + n * 0.31 or long and 2.95 or 1.27) -- «Правый Shift» шире обычной таблички
	local f = Ui.plate(parent, long and "tagw" or "tag", x, y, w, h, p)
	if n > 7 and f:IsA("ImageLabel") then f.ScaleType = Enum.ScaleType.Slice f.SliceCenter = Rect.new(44, 20, 255, 80) f.SliceScale = h / 101 end
	Ui.text(f, key, w * 0.14, h * 0.14, w * 0.72, h * 0.72, { max = h * 0.66, line = 0, z = (p and p.ZIndex or 1) + 1 })
	return f, w
end
-- клавиша действия id: сама меняется, когда игрок поставил свою. slim: место под длинное имя не нужно
function Ui.live(parent, id: string, x, y, h, p: any?)
	local Keys = require(script.Parent.UiKeys)
	local f
	local function draw() if f then f:Destroy() end f = Ui.tag(parent, Keys.label(id), x, y, h, p) end
	draw()
	local c c = Keys.changed:Connect(function() if parent.Parent then draw() else c:Disconnect() end end)
end
-- полоса из делений; set(доля, цвет)
function Ui.bar(parent, x, y, w, h, p: any?)
	local b = Ui.plate(parent, "bar", x, y, w, h, p)
	local z = (p and p.ZIndex or 1) + 1
	local px, py = w * 0.0265 + 0.5, h * 0.24 -- окно рамки: 2,6% ширины с каждого края, полоса не вылезает на рамку
	local clip = Ui.box(b, px, py, w - px * 2, h - py * 2, { ClipsDescendants = true, ZIndex = z })
	local fill = Ui.plate(clip, "fill", 0, 0, w - px * 2, h - py * 2, { ZIndex = z })
	return b, function(v, color)
		clip.Size = UDim2.fromOffset((w - px * 2) * math.clamp(v, 0, 1), h - py * 2)
		if color then fill.ImageColor3 = color end
	end
end
-- кнопка-шильдик; on: выбрана (жёлтая). Отдаёт кнопку, надпись и переключатель
function Ui.button(parent, s: string, x, y, w, h, fn: any, on: boolean?)
	local b = Ui.plate(parent, on and "btnOn" or "btn", x, y, w, h, { button = true })
	local t = Ui.text(b, s, w * 0.11, h * 0.16, w * 0.78, h * 0.68, { max = h * 0.5, color = on and C.ink or C.bone, line = on and 0 or 1.2, z = 2 })
	local function set(v)
		Ui.set(b, v and "btnOn" or "btn")
		t.TextColor3 = v and C.ink or C.bone
		local st = t:FindFirstChildOfClass("UIStroke") if st then st.Enabled = not v end
	end
	b.MouseEnter:Connect(function() b.ImageColor3 = C3(255, 255, 255) t.TextTransparency = 0 Tween:Create(b, TweenInfo.new(0.1), { ImageColor3 = C3(225, 232, 214) }):Play() end)
	b.MouseLeave:Connect(function() Tween:Create(b, TweenInfo.new(0.1), { ImageColor3 = C3(255, 255, 255) }):Play() end)
	b.Activated:Connect(function() Ui.pop(b, 0.95) fn() end)
	return b, t, set
end
-- кнопка с клавишей на экране бойца: слово ровно по середине таблички, клавиша слева. Длинная клавиша (SHIFT) сдвигает слово на середину оставшегося места
function Ui.hot(parent, s: string, id: string, fn: any)
	local Keys = require(script.Parent.UiKeys)
	local W, H = 196, 44.6
	local b, t = Ui.button(parent, s, 0, 0, W, H, fn)
	t:FindFirstChildOfClass("UITextSizeConstraint").MaxTextSize = 16
	Ui.live(b, id, 19, (H - 18) / 2, 18, { ZIndex = 2 })
	local function put()
		local long = utf8.len(Keys.label(id)) > 2
		t.Size, t.Position = UDim2.fromOffset(long and 104 or 108, 24), UDim2.fromOffset(long and 77 or W / 2 - 54, H / 2 - 12)
	end
	put()
	Keys.changed:Connect(put)
	return b
end
function Ui.pop(f, from: number?)
	local s = f:FindFirstChild("Pop") or new("UIScale", f, { Name = "Pop" })
	s.Scale = from or 0.9
	Tween:Create(s, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end
return Ui
