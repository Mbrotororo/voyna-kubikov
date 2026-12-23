-- Экран загрузки: наша картинка и полоса. За ним прогреваем всё оружие: картинки на моделях Roblox скачивает только когда модель первый раз видна, иначе оружие в руках сначала белое.
local RF, RS, Run = game:GetService("ReplicatedFirst"), game:GetService("ReplicatedStorage"), game:GetService("RunService")
local CP, Tween = game:GetService("ContentProvider"), game:GetService("TweenService")
local me = game:GetService("Players").LocalPlayer
local PIC = { 137986064610423, 136085677001247, 106307535286431, 120804028626391 } -- четыре куска картинки: верх слева, верх справа, низ слева, низ справа
local function new(c, p, d) local o = Instance.new(c) for k, v in d do o[k] = v end o.Parent = p return o end
local gui = new("ScreenGui", me:WaitForChild("PlayerGui"), { Name = "Загрузка", IgnoreGuiInset = true, DisplayOrder = 1000, ResetOnSpawn = false })
local back = new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(22, 20, 18), BorderSizePixel = 0 })
-- картинка 16 на 9 закрывает весь экран при любой форме
local pic = new("Frame", back, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
local function cover() local v = workspace.CurrentCamera.ViewportSize local w = math.max(v.X, v.Y * 16 / 9) pic.Size = UDim2.fromOffset(math.ceil(w), math.ceil(w * 9 / 16)) end
cover() workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(cover)
local imgs = {}
for i, id in PIC do imgs[i] = new("ImageLabel", pic, { BackgroundTransparency = 1, Position = UDim2.fromScale((i - 1) % 2 * 0.5, (i - 1) // 2 * 0.5), Size = UDim2.new(0.5, 1, 0.5, 1), Image = "rbxassetid://" .. string.format("%d", id) }) end
local FACE = Font.new("rbxasset://fonts/families/RobotoCondensed.json", Enum.FontWeight.Heavy)
-- низ экрана: стальной жёлоб с камуфляжными секциями, над ним слово и проценты. Считаем для 1280 на 760, дальше тянет UIScale
local base = new("Frame", back, { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, 0), Size = UDim2.fromOffset(1180, 118), BackgroundTransparency = 1 })
local fit = new("UIScale", base, {})
local function scale() local v = workspace.CurrentCamera.ViewportSize fit.Scale = math.clamp(math.min(v.X / 1280, v.Y / 560), 0.3, 2) end
scale() workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(scale)
local function label(x, w, text, side) local t = new("TextLabel", base, { Position = UDim2.fromOffset(x, 8), Size = UDim2.fromOffset(w, 40), BackgroundTransparency = 1, FontFace = FACE, Text = text, TextColor3 = Color3.fromRGB(236, 230, 212), TextSize = 38, TextXAlignment = side }) new("UIStroke", t, { Thickness = 1.6, Color = Color3.fromRGB(20, 18, 16), Transparency = 0.35 }) return t end
label(10, 500, "ЗАГРУЗКА", Enum.TextXAlignment.Left)
local num = label(970, 200, "0%", Enum.TextXAlignment.Right)
local function steel(p, id, w, h, d) d.Size, d.BackgroundTransparency, d.Image, d.ScaleType, d.ImageRectSize = UDim2.fromOffset(w, h), 1, "rbxassetid://" .. string.format("%d", id), Enum.ScaleType.Stretch, d.ImageRectSize return new("ImageLabel", p, d) end
local rail = steel(base, 115735197777710, 1180, 44, { Position = UDim2.fromOffset(0, 54), ImageRectSize = Vector2.new(1000, 73) })
local clip = new("Frame", rail, { Position = UDim2.fromOffset(32, 12), Size = UDim2.fromOffset(0, 20), BackgroundTransparency = 1, ClipsDescendants = true })
local bits = {} for i = 0, 1 do bits[i + 1] = steel(clip, 95348905373190, 558, 20, { Position = UDim2.fromOffset(i * 558, 0), ImageRectSize = Vector2.new(1000, 49) }) end
RF:RemoveDefaultLoadingScreen()
local shown = 0
local function go(k) shown = math.max(shown, k) Tween:Create(clip, TweenInfo.new(0.35), { Size = UDim2.fromOffset(1116 * shown, 20) }):Play() end
clip:GetPropertyChangedSignal("Size"):Connect(function() num.Text = math.floor(clip.Size.X.Offset / 11.16 + 0.5) .. "%" end)
pcall(CP.PreloadAsync, CP, { imgs[1], imgs[2], imgs[3], imgs[4], rail, bits[1] })
go(0.08)
local t0 = os.clock()
if not game:IsLoaded() then game.Loaded:Wait() end
go(0.3)
while not workspace:GetAttribute("ready") and os.clock() - t0 < 25 do task.wait(0.05) end
-- все модели оружия сеткой перед камерой, под картинкой их не видно
local art = RS:WaitForChild("GunArt", 8)
-- форма и броня качаются следом, игру не держат
task.spawn(function() local sa = RS:WaitForChild("SuitArt", 8) if sa then local l = {} for _, d in sa:GetDescendants() do if d:IsA("MeshPart") or d:IsA("SurfaceAppearance") then table.insert(l, d) end end pcall(CP.PreloadAsync, CP, l) end end)
if art then
	-- сначала скачать сами модели и картинки экрана
	local want, n, ended = {}, 0, false
	for _, p in art:GetDescendants() do if p:IsA("MeshPart") then table.insert(want, p) end end
	for _, a in require(RS.Shared.HudArt) do table.insert(want, "rbxassetid://" .. string.format("%d", a[1])) end
	task.spawn(function() pcall(function() CP:PreloadAsync(want, function() n += 1 end) end) ended = true end)
	local t = os.clock()
	while not ended and os.clock() - t < 15 do task.wait(0.05) go(0.3 + 0.35 * math.min(n / #want, 1)) end
	local home = new("Folder", workspace.CurrentCamera, { Name = "Прогрев" })
	local list = {}
	for _, m in art:GetChildren() do
		local c = m:Clone()
		for _, p in c:GetDescendants() do if p:IsA("BasePart") then p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false end end
		c.Parent = home table.insert(list, c)
	end
	-- показываем крупно, по шесть: иначе Roblox скачает только мутную мелкую картинку
	local PER, page = 6, 0
	local pages = math.ceil(#list / PER)
	local size = {} for i, c in list do local _, e = c:GetBoundingBox() size[i] = math.max(e.Z, e.Y * 1.6, e.X, 0.4) end
	local step = Run.RenderStepped:Connect(function()
		local cam = workspace.CurrentCamera
		local v = cam.ViewportSize
		local H = 2 * math.tan(math.rad(cam.FieldOfView / 2)) -- высота кадра на расстоянии 1
		local w = H * v.X / v.Y / 3
		for i, c in list do
			local k = i - 1 - page * PER
			if k < 0 or k >= PER then c:PivotTo(CFrame.new(0, -400, 0)) continue end
			local d = size[i] / w * 1.05
			local mid = c:GetBoundingBox()
			local at = cam.CFrame * CFrame.new((k % 3 - 1) * w * d, (0.5 - k // 3) * H / 2 * d, -d) * CFrame.Angles(0, math.pi / 2, 0)
			c:PivotTo(at * mid:ToObjectSpace(c:GetPivot()))
		end
	end)
	for n = 1, pages do
		page = n - 1
		local t1, calm = os.clock(), 0
		while os.clock() - t1 < 1.2 do
			local dt = task.wait(0.05)
			calm = CP.RequestQueueSize == 0 and calm + dt or 0
			if os.clock() - t1 > 0.55 and calm > 0.25 then break end
		end
		go(0.65 + 0.35 * n / pages)
	end
	step:Disconnect() home:Destroy()
end
-- карта вокруг достраивается под этой же картинкой
do local t = os.clock() while not workspace:GetAttribute("landReady") and os.clock() - t < 20 do task.wait(0.05) end end
go(1)
task.wait(0.35)
workspace:SetAttribute("loaded", true)
-- ангар зажигает лампы ещё под этой картинкой
if not RS:GetAttribute("NoHangar") then local t = os.clock() while not workspace:GetAttribute("hangar") and os.clock() - t < 9 do task.wait(0.05) end end
local ti = TweenInfo.new(0.5)
for _, o in back:GetDescendants() do
	if o:IsA("ImageLabel") then Tween:Create(o, ti, { ImageTransparency = 1 }):Play() elseif o:IsA("TextLabel") then Tween:Create(o, ti, { TextTransparency = 1 }):Play() elseif o:IsA("UIStroke") then Tween:Create(o, ti, { Transparency = 1 }):Play() elseif o:IsA("Frame") then Tween:Create(o, ti, { BackgroundTransparency = 1 }):Play() end
end
Tween:Create(back, ti, { BackgroundTransparency = 1 }):Play()
task.wait(0.55)
gui:Destroy()
