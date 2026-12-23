-- Начальная комната: сюда игрок попадает при входе. Встал в красное или синее кольцо и постоял секунду: выбрал сторону. Малые кольца открывают ангар.
-- Зал из Blender (tools/hall), модели собирает tools/studio/hall.luau в ReplicatedStorage.HallArt, места взяты из HallPlan. Кто где стоит и сколько мест, решает сервер (Lobby).
-- Зал есть, только пока игрок в нём: вышел в бой или открыл ангар, и комнаты нет.
local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Run = game:GetService("RunService")
local L = game:GetService("Lighting")
local Tween = game:GetService("TweenService")
local me = Players.LocalPlayer
local Plan = require(RS.Shared.HallPlan)
local Ui = require(script.Parent.Ui)
local World = require(script.Parent.MenuWorld)
local Gun = require(script.Parent.Gun)
local Hall = { order = 74, open = false }
local V, CF, C3, rad, C = Vector3.new, CFrame.new, Color3.fromRGB, math.rad, Ui.C
local AT = Plan.at
local cam = workspace.CurrentCamera
local SIDE = { red = { name = "Красные", col = C3(236, 66, 44), art = 111034533135054 }, blue = { name = "Синие", col = C3(70, 150, 255), art = 91944608203141 } }
local SHOP = { machine = { "Техника", "v_t90m" }, gun = { "Оружие", "g_ak12" }, suit = { "Форма", "u_power_stal" } }
local HOLD = 1.3 -- сколько секунд стоять в кольце
local home: Folder
local fills, boards = {}, {}

local function part(size, cf, col, mat)
	local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size, p.CFrame, p.Color, p.Material, p.TopSurface, p.BottomSurface = size, CF(AT) * cf, col, mat or Enum.Material.SmoothPlastic, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth p.Parent = home
	return p
end
-- табло над воротами: сторона и сколько в ней людей
local function board(side: string, x: number)
	local q = SIDE[side]
	local p = part(V(22.8, 5.7, 0.1), CF(x, 24.3, -38.72), C3(10, 11, 12))
	local g = Instance.new("SurfaceGui") g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence, g.Brightness = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40, 0, 1.4 g.Parent = p
	Ui.box(g, 0, 0, 912, 10, { BackgroundTransparency = 0, BackgroundColor3 = q.col }) Ui.box(g, 0, 218, 912, 10, { BackgroundTransparency = 0, BackgroundColor3 = q.col })
	Ui.text(g, q.name, 40, 34, 500, 160, { max = 100, left = true, heavy = true, color = q.col, line = 0 })
	boards[side] = Ui.text(g, "", 540, 34, 332, 160, { max = 100, right = true, heavy = true, color = C.amber, line = 0 })
end
-- вывеска над кольцом
local function sign(x: number, z: number, y: number, text: string, art: string)
	local p = part(V(1, 1, 1), CF(x, y, z), C3(0, 0, 0)) p.Transparency = 1
	local g = Instance.new("BillboardGui") g.Size, g.LightInfluence, g.MaxDistance, g.AlwaysOnTop = UDim2.fromOffset(560, 160), 0, 150, false g.Adornee = p g.Parent = p
	local w = 214
	local f = Ui.new("Frame", g, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(w, 52), BackgroundTransparency = 1 })
	Ui.fit(f)
	local pl = Ui.plate(f, "feed", 0, 0, w, 52)
	Ui.img(pl, art, 16, 11, 62, 29, { ZIndex = 2 })
	Ui.text(pl, text, 84, 12, w - 102, 27, { max = 23, left = true, heavy = true, z = 2 })
end
-- круг, который наливается светом, пока игрок стоит внутри
local function fill(id: string)
	local q = Plan.rings[id]
	local p = part(V(0.06, 1, 1), CF(q[1], 0.16, q[2]) * CFrame.Angles(0, 0, rad(90)), SIDE[id] and SIDE[id].col or C3(255, 214, 120), Enum.Material.Neon)
	p.Shape, p.Transparency = Enum.PartType.Cylinder, 1
	fills[id] = { p = p, x = q[1], z = q[2], r = q[3], k = 0, armed = true }
end
local function guns()
	local art = RS:WaitForChild("GunArt", 10)
	if not art then return end
	local list = {}
	for _, id in { "ak12", "m4", "ak74m", "svd", "pkm", "m82", "m249", "shotgun", "rpg7", "javelin", "igla", "stinger", "pp19", "hammer", "saw", "wrench", "pm", "m9" } do if art:FindFirstChild(id) then table.insert(list, art[id]) end end
	for _, m in art:GetChildren() do if #list < 24 and not table.find(list, m) and #m:GetChildren() > 0 then table.insert(list, m) end end
	for i, m in list do
		if i > 24 then break end
		local lo, hi = V(1, 1, 1) * 1e3, V(1, 1, 1) * -1e3
		for _, p in m:GetChildren() do if p:IsA("BasePart") then
			local h = p.Size / 2
			for _, s in { V(1, 1, 1), V(-1, 1, 1), V(1, -1, 1), V(1, 1, -1), V(-1, -1, 1), V(-1, 1, -1), V(1, -1, -1), V(-1, -1, -1) } do local c = p.CFrame * (h * s) lo = lo:Min(c) hi = hi:Max(c) end
		end end
		local e, mid = hi - lo, (lo + hi) / 2
		local s = math.min(1.35, 5 / e.Z, 2.3 / e.Y)
		local row, col = (i - 1) % 4, (i - 1) // 4
		local at = CF(AT + V(55.38 - e.X * s / 2, 15.2 - row * 2.75, -8 + col // 2 * 11.4 + (col % 2 == 0 and -2.65 or 2.65)))
		for _, p in m:GetChildren() do if p:IsA("BasePart") then
			local c = p:Clone() c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			c.Size *= s c.CFrame = at * CF((p.CFrame.Position - mid) * s) * p.CFrame.Rotation c.Parent = home
		end end
	end
end
local function people()
	local ok, MV = pcall(require, script.Parent.MachineView)
	local Cat = require(RS.Shared.Catalog)
	if ok then local m = MV.build(Cat.spec("t90m")) m.model.Parent = home MV.place(m, CF(AT + V(-43, 0.38, 15))) end
	local body = RS:WaitForChild("Body", 10)
	if not body then return end
	for _, q in { { "power:stal", "pkm", 48.4, 27, 100 }, { "army:les", "ak12", 47.4, 31, 90 }, { "sniper:trava", "svd", 48.4, 35, 78 } } do
		local m = body:Clone() m:SetAttribute("Suit", q[1]) m:SetAttribute("Gun", q[2]) m.HumanoidRootPart.Anchored = true
		m.HumanoidRootPart.CFrame = CF(AT + V(q[3], 3.95, q[4])) * CFrame.Angles(0, rad(q[5]), 0) m.Parent = home m:AddTag("Man")
	end
end
function Hall.build()
	if home then return end
	home = Instance.new("Folder") home.Name = "Зал выбора"
	for _, t in RS.HallArt:GetChildren() do local p = t:Clone() p.CFrame = CF(AT) * t.CFrame p.Parent = home end
	board("red", -30) board("blue", 30)
	for side, x in { red = -50.6, blue = 50.6 } do
		local p = part(V(13.3, 7.8, 0.12), CF(x, 18.4, -40.8), side == "red" and C3(120, 20, 18) or C3(24, 54, 122), Enum.Material.Fabric)
		local t = Instance.new("Texture") t.Face, t.Texture, t.StudsPerTileU, t.StudsPerTileV = Enum.NormalId.Back, "rbxassetid://" .. string.format("%d", SIDE[side].art), 13.3, 7.8 t.Parent = p
	end
	for id in Plan.rings do fill(id) end
	for id, q in SHOP do local r = Plan.rings[id] sign(r[1], r[2], 7.4, q[1], q[2]) end
	-- пыль в лучах из ворот
	local air = part(V(100, 18, 50), CF(0, 12, -14), C3(0, 0, 0)) air.Transparency = 1
	local e = Instance.new("ParticleEmitter") e.Texture = "rbxassetid://" .. string.format("%d", require(RS.Shared.SunArt).glow) e.LightEmission, e.LightInfluence, e.Rate, e.Lifetime = 1, 0, 22, NumberRange.new(7, 11)
	e.Speed, e.SpreadAngle, e.Size, e.Color = NumberRange.new(0.15, 0.6), Vector2.new(180, 180), NumberSequence.new(0.14, 0.22), ColorSequence.new(C3(255, 214, 150))
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.4), NumberSequenceKeypoint.new(0.7, 0.5), NumberSequenceKeypoint.new(1, 1) }) e.Parent = air
	task.spawn(guns) task.spawn(people)
	home.Parent = nil
end

local function count(side: string): number
	local n = 0
	for _, p in Players:GetPlayers() do if p:GetAttribute("Side") == side then n += 1 end end
	return n
end
local function tell()
	for side, t in boards do local n = count(side) t.Text = n >= Plan.max and "МЕСТ НЕТ" or n .. " / " .. Plan.max end
end
local tick_, cc
-- показать или убрать зал
function Hall.show(on: boolean, hangar: boolean?)
	if on == Hall.open then return end
	Hall.build()
	Hall.open = on
	if on then
		World.show(true, false, AT + V(0, 0, Plan.view))
		cc = L:FindFirstChildOfClass("ColorCorrectionEffect") if cc then cc.Enabled = false end
		home.Parent = workspace
		Gun.setOff(true)
		me.CameraMode = Enum.CameraMode.Classic me.CameraMaxZoomDistance = 14 me.CameraMinZoomDistance = 7
		local h = me.Character and me.Character:FindFirstChildOfClass("Humanoid") if h then h.CameraOffset = V(0, 1.2, 0) end
		for _, q in fills do q.k = 0 q.p.Transparency = 1 end
		tell()
		tick_ = Run.RenderStepped:Connect(World.step)
		-- камера не выходит за стены
		Run:BindToRenderStep("hall", Enum.RenderPriority.Camera.Value + 6, function()
			local c = cam.CFrame
			local p = c.Position - AT
			cam.CFrame = c.Rotation + AT + V(math.clamp(p.X, -53, 53), math.clamp(p.Y, 1.2, 22), math.clamp(p.Z, -36, 38))
		end)
		if not workspace:GetAttribute("hangar") then task.delay(2.6, function() workspace:SetAttribute("hangar", true) end) end
	else
		tick_:Disconnect() Run:UnbindFromRenderStep("hall")
		home.Parent = nil
		if not hangar then if cc then cc.Enabled = true end World.show(false) end -- в ангаре аэродром и свет остаются, их уже взял он
	end
end

Hall.On = false
function Hall.start()
	if RS:GetAttribute("NoHangar") or not RS:WaitForChild("HallArt", 5) then return end
	Hall.On = true
	local ev = RS:WaitForChild("Hall")
	local Menu = require(script.Parent.MenuHangar)
	-- занавес на время перехода и сообщение
	local gui = Ui.gui("Переход", 40)
	local veil = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = C3(16, 17, 16), BackgroundTransparency = 1, BorderSizePixel = 0 })
	local note = Ui.dock(gui, 0.5, 0, 0, 92, 420, 60) Ui.plate(note, "feed", 0, 0, 420, 60) note.Visible = false
	local noteT = Ui.text(note, "", 22, 14, 376, 31, { max = 24, z = 2 })
	local function say(s) noteT.Text = Ui.up(s) note.Visible = true Ui.pop(note, 0.9) local k = os.clock() note:SetAttribute("k", k) task.delay(2.2, function() if note:GetAttribute("k") == k then note.Visible = false end end) end
	local wait_, held = false, false
	ev.OnClientEvent:Connect(function(what, r)
		if what == "join" then
			wait_ = false
			if r ~= "ok" then say(r == "full" and "На этой стороне нет мест" or r == "many" and "Там уже больше людей, иди к другим" or "Встань в кольцо ещё раз") end
		elseif what == "out" then
			if r == "ok" then if Menu.open then Menu.show(false, true) end elseif r == "hurt" then say("Раненым из боя не уйти") end
		end
	end)
	for _, p in Players:GetPlayers() do p:GetAttributeChangedSignal("Side"):Connect(tell) end
	Players.PlayerAdded:Connect(function(p) p:GetAttributeChangedSignal("Side"):Connect(tell) tell() end)
	Players.PlayerRemoving:Connect(function() task.defer(tell) end)
	Run.Heartbeat:Connect(function(dt)
		local ch = me.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart")
		local inside = ch ~= nil and ch:GetAttribute("Hall") == true
		local p = r and r.Position - AT
		local near = p and math.abs(p.X) < 70 and math.abs(p.Y) < 40 and math.abs(p.Z) < 60
		local want = inside and near and not Menu.open and not (ch :: Model):GetAttribute("Hangar")
		if want ~= Hall.open then
			Hall.show(want, Menu.open)
			held = held or want
		end
		-- вышел в бой: оружие и вид от первого лица возвращаются, как только сервер снял признак комнаты
		if held and not Hall.open and r and not inside and not Menu.open then held = false if not (ch :: Model):GetAttribute("In") then Gun.setOff(false) end end
		local dark = inside and not want and not Menu.open and workspace:GetAttribute("loaded")
		veil.BackgroundTransparency = dark and 0 or math.min(veil.BackgroundTransparency + dt * 2.6, 1)
		if not Hall.open or not p then return end
		for id, q in fills do
			local d = math.sqrt((p.X - q.x) ^ 2 + (p.Z - q.z) ^ 2)
			local on = d < q.r - 0.6
			if not on then q.armed = true end
			q.k = math.clamp(q.k + (on and q.armed and not wait_ and dt / HOLD or -dt * 2.5), 0, 1)
			local s = math.max((q.r - 0.9) * 2 * q.k, 0.1)
			q.p.Size = V(0.06, s, s) q.p.Transparency = q.k > 0 and 0.45 or 1
			if q.k >= 1 then
				q.armed = false q.k = 0
				if SIDE[id] then wait_ = true veil.BackgroundTransparency = 0.2 ev:FireServer("join", id) task.delay(3, function() wait_ = false end)
				else Menu.show(true, false, id) end
				break
			end
		end
	end)
end
return Hall
