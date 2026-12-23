-- Прицел, сетка в оптике, отметка попадания и кровь по краям экрана. Ячейки и здоровье делает GunBar.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Parts = require(RS.Shared.GunParts)
local Gun = require(script.Parent.Gun)
local View = require(script.Parent.GunView)
local Fx = require(script.Parent.GunFx)
local Sight = require(RS.Shared.Sight)
local cam = workspace.CurrentCamera
local Hud = { order = 60 }
local C3, U2 = Color3.fromRGB, UDim2.new
local function new(c, p, d) local o = Instance.new(c) for k, v in d do o[k] = v end o.Parent = p return o end
local function bar(p, x, y, w, h, c, t) return new("Frame", p, { AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.5, x, 0.5, y), Size = UDim2.fromOffset(w, h), BackgroundColor3 = c or C3(20, 20, 20), BackgroundTransparency = t or 0, BorderSizePixel = 0 }) end

function Hud.start()
	local gui = new("ScreenGui", me:WaitForChild("PlayerGui"), { Name = "Прицел", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 5 })
	local center = new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	-- перекрестье: четыре коротких штриха, расходятся при стрельбе
	local cross = {}
	for i, d in { { 0, -1 }, { 0, 1 }, { -1, 0 }, { 1, 0 } } do
		local f = bar(center, 0, 0, d[1] == 0 and 1.5 or 5, d[1] == 0 and 5 or 1.5, C3(255, 255, 255))
		new("UIStroke", f, { Thickness = 0.8, Color = C3(24, 24, 24), Transparency = 0.45 })
		cross[i] = { f = f, d = d }
	end
	-- свой прицел, нарисованный игроком, вместо обычного
	local own = new("Frame", center, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	local has = false
	local function wear()
		own:ClearAllChildren()
		local p = me:GetAttribute("own_sight") and Sight.read(me:GetAttribute("sight")) or nil
		has = p ~= nil
		if p then Sight.draw(own, p, p.size) end
	end
	me:GetAttributeChangedSignal("sight"):Connect(wear) me:GetAttributeChangedSignal("own_sight"):Connect(wear) wear()
	-- отметка попадания
	local mark = new("Frame", center, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(44, 44), BackgroundTransparency = 1, Rotation = 45 })
	local ml = {}
	for i, d in { { 0, -10 }, { 0, 10 }, { -10, 0 }, { 10, 0 } } do ml[i] = bar(mark, d[1], d[2], d[1] == 0 and 2 or 8, d[1] == 0 and 8 or 2, C3(255, 255, 255)) new("UIStroke", ml[i], { Thickness = 1, Color = C3(20, 20, 20), Transparency = 0.3 }) end
	local mt = -9
	Gun.mark = function(head, dead) mt = os.clock() for _, f in ml do f.BackgroundColor3 = dead and C3(236, 52, 40) or head and C3(255, 206, 60) or C3(255, 255, 255) end end
	-- кровь по углам при ранении
	local blood, bt = {}, 0
	for i, q in { { 0.03, 0.1, 20 }, { 0.97, 0.16, 200 }, { 0.05, 0.92, 100 }, { 0.95, 0.9, 300 } } do
		blood[i] = new("ImageLabel", gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(q[1], q[2]), Size = UDim2.fromScale(0.36, 0.36), SizeConstraint = Enum.SizeConstraint.RelativeXX, BackgroundTransparency = 1, Image = "rbxassetid://" .. string.format("%d", Parts.fx["blood" .. (i % 3 + 1)]), ImageTransparency = 1, Rotation = q[3] })
	end
	Gun.hurt = function(dmg) bt = math.min(1, bt + 0.25 + dmg / 90) end
	-- оптика: чёрная маска с круглым окном и сетка
	local scope = new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false, ZIndex = 3 })
	local eye = new("Frame", scope, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.94, 0.94), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, ZIndex = 3 })
	new("UICorner", eye, { CornerRadius = UDim.new(1, 0) })
	new("UIStroke", eye, { Thickness = 1400, Color = C3(4, 4, 5) })
	local rim = new("Frame", scope, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.94, 0.94), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, ZIndex = 4 })
	new("UICorner", rim, { CornerRadius = UDim.new(1, 0) }) new("UIStroke", rim, { Thickness = 9, Color = C3(18, 18, 20) })
	local nets = {}
	local function net(id) local f = new("Frame", scope, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.94, 0.94), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, Visible = false, ZIndex = 5 }) nets[id] = f return f end
	local function ln(f, x, y, w, h, c, r) local b = new("Frame", f, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + x, 0.5 + y), Size = U2(w < 0 and 0 or w, w < 0 and -w or 0, h < 0 and 0 or h, h < 0 and -h or 0), BackgroundColor3 = c or C3(10, 10, 10), BorderSizePixel = 0, Rotation = r or 0, ZIndex = 5 }) return b end
	do -- СВД: угольники, поправки вбок, дальномерная кривая
		local f = net("pso")
		for i = 0, 3 do local y = i * 0.052 ln(f, -0.0075, y + 0.008, 0.022, -2, nil, -45) ln(f, 0.0075, y + 0.008, 0.022, -2, nil, 45) end
		for i = 1, 10 do for _, s in { -1, 1 } do ln(f, s * (0.03 + i * 0.019), 0.006, -2, i % 5 == 0 and 0.026 or 0.014) end end
		for i = 0, 8 do local x = -0.3 + i * 0.022 ln(f, x, 0.24 - 0.05 / (0.3 + i * 0.09), 0.024, -2, nil, 22 - i * 2) end
		ln(f, -0.21, 0.255, 0.21, -2)
	end
	do -- М82: крест с точками
		local f = net("mil")
		for _, s in { -1, 1 } do ln(f, s * 0.3, 0, 0.3, -5) ln(f, 0, s * 0.3, -5, 0.3) ln(f, s * 0.078, 0, 0.145, -1.5) ln(f, 0, s * 0.078, -1.5, 0.145) for i = 1, 4 do ln(f, s * i * 0.03, 0, -5, -5) ln(f, 0, s * i * 0.03, -5, -5) end end
	end
	do -- РПГ: маленький плюс (решение 1DEX1)
		local f = net("pgo")
		for _, q in { { 0.054, 4, C3(16, 16, 16) }, { 0.05, 2, C3(255, 255, 255) } } do ln(f, 0, 0, q[1], -q[2], q[3]) ln(f, 0, 0, -q[2], q[1], q[3]) end
	end
	do -- Джавелин: рамка захвата
		local f = net("clu")
		local G = C3(120, 255, 130)
		for _, x in { -1, 1 } do for _, y in { -1, 1 } do ln(f, x * 0.13, y * 0.1, 0.05, -3, G) ln(f, x * 0.154, y * 0.085, -3, 0.034, G) end end
		ln(f, 0, 0, 0.05, -2, G) ln(f, 0, 0, -2, 0.05, G)
	end
	-- дальномер: сколько метров до того, на что смотрит перекрестье
	local METER = { pso = { 0.1, 0.1, C3(255, 214, 110) }, mil = { 0.1, 0.1, C3(255, 214, 110) }, pgo = { 0.04, 0.035, C3(255, 214, 110) }, clu = { 0.17, 0.125, C3(140, 255, 150) } }
	local meter = new("TextLabel", scope, { AnchorPoint = Vector2.new(0, 0.5), Size = UDim2.fromScale(0.16, 0.026), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundTransparency = 1, FontFace = require(script.Parent.Ui).FONT, TextScaled = true, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5, Text = "" })
	new("UIStroke", meter, { Thickness = 1, Color = C3(16, 16, 16), Transparency = 0.4 })
	local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude
	local mAt = 0
	local function measure()
		rp.FilterDescendantsInstances = { Fx.home, cam, me.Character }
		local d = cam.CFrame.LookVector * 9000
		local r = workspace:Raycast(cam.CFrame.Position, d, rp)
		if Fx.extra then r = Fx.extra({ pos = cam.CFrame.Position }, d, r and r.Distance or 9000) or r end
		return r and (r.Position - cam.CFrame.Position).Magnitude / 3.57 or nil
	end
	Hud.measure = measure
	local spread = 0
	Run.RenderStepped:Connect(function(dt)
		local g = require(RS.Shared.Guns).By[Gun.id]
		local a = View.st.a
		local sc = View.scoped
		scope.Visible = sc ~= nil and not Gun.away()
		for id, f in nets do f.Visible = id == sc end
		if sc and os.clock() > mAt then
			mAt = os.clock() + 0.08
			local q, d = METER[sc] or METER.mil, measure()
			meter.Position = UDim2.new(0.5, 0, 0.5 + q[2], 0) + UDim2.fromOffset(q[1] * scope.AbsoluteSize.Y, 0) meter.TextColor3 = d and g and g.reach and d > g.reach and C3(255, 92, 72) or q[3] -- красным: пуля туда не долетит
			meter.Text = d and string.format("%d м", math.floor(d + 0.5)) or "нет цели"
		end
		local want = g and (g.hip or 0.6) * 1.6 + View.st.move * 3 + (View.st.cyc < 0.12 and 4 or 0) or 0
		spread += (want - spread) * math.min(dt * 14, 1)
		local vis = g and not Gun.away() and not sc and g.kind ~= "heal" and (a < 0.4 or not g.aim or Gun.third)
		own.Visible = vis == true and has
		for _, q in cross do q.f.Visible = vis == true and not has q.f.Position = U2(0.5, q.d[1] * (3.6 + spread), 0.5, q.d[2] * (3.6 + spread)) end
		local m = os.clock() - mt
		mark.Visible = m < 0.24
		local s = 44 + 22 * math.max(0, 1 - m / 0.08) mark.Size = UDim2.fromOffset(s, s)
		bt = math.max(0, bt - dt * 0.32)
		for _, b in blood do b.ImageTransparency = 1 - math.min(bt, 1) * 0.85 end
	end)
end
return Hud
