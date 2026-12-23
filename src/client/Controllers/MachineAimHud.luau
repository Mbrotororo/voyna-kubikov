-- Экран артиллерии: вид наискосок сверху, круг разброса лежит на земле, метры до точки и сколько лететь снаряду.
-- Отметки вокруг круга показывают, сколько ракет осталось в залпе. Бойцы и техника у точки обведены.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Ui = require(script.Parent.Ui)
local D = require(script.Parent.MachineDrive)
local Aim = require(script.Parent.MachineAim)
local Hud = { order = 63 }
local MW = require(script.Parent.MachineWorld)
local Land = require(script.Parent.MapLand)
local Ground = require(RS.Shared.Ground)
local CS = game:GetService("CollectionService")
local Players = game:GetService("Players")
local me = Players.LocalPlayer
local C, U, V2, V = Ui.C, UDim2.fromOffset, Vector2.new, Vector3.new
local N, MANY = 56, 28 -- отрезков в круге, сколько целей обводить сразу
local function dim(c, k) return Color3.new(c.R * k, c.G * k, c.B * k) end
local DIM = { red = dim(C.red, 0.8), bone = dim(C.bone, 0.72), amber = Color3.fromRGB(214, 118, 16) }
local FOE, ALLY = Color3.fromRGB(255, 62, 48), Color3.fromRGB(92, 168, 255)
local MID = V2(0.5, 0.5)
local cam = workspace.CurrentCamera

function Hud.start()
	local gui = Ui.gui("Артиллерия", 6)
	local all = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	local dot = Ui.new("Frame", all, { AnchorPoint = MID, Position = UDim2.fromScale(0.5, 0.5), Size = U(5, 5), BackgroundColor3 = C.bone, BorderSizePixel = 0 }) Ui.new("UICorner", dot, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", dot, { Thickness = 1, Color = C.ink, Transparency = 0.3 })
	-- круг разброса лежит на земле и повторяет её бугры: светлая линия на тёмной подложке, четыре зубца внутрь, снаружи по отметке на ракету залпа
	local home = Instance.new("Folder") home.Name = "Круг"
	local function bar(light)
		local p = Instance.new("Part")
		p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
		p.Material = light and Enum.Material.Neon or Enum.Material.SmoothPlastic
		p.Color = light and C.bone or Color3.new(0, 0, 0) p.Transparency = light and 0 or 0.45
		p.Parent = home
		return p
	end
	local line, under, teeth, pips = {}, {}, {}, {}
	for i = 1, N do line[i], under[i] = bar(true), bar(false) end
	for i = 1, 4 do teeth[i] = bar(true) end
	local function lay(p, a, b, w, up, over) p.Size = V(w, 0.12, (b - a).Magnitude + (over or 0)) p.CFrame = CFrame.lookAt((a + b) / 2 + V(0, up, 0), b + V(0, up, 0)) end
	local function on(at, a, r) local x, z = at.X + math.sin(a) * r, at.Z + math.cos(a) * r return V(x, Ground.height(x, z), z) end
	-- бойцы и техника рядом с точкой обведены: враги красным, свои синим. Сквозь дома и холмы не видно
	local marks = Instance.new("Folder") marks.Name = "Обводка" marks.Parent = me:WaitForChild("PlayerGui")
	local pool, markT = {}, 0
	local function mark(m, at, R)
		local list, aboard = {}, {}
		for _, q in MW.All do
			for _, u in q.seats do aboard[u] = true end
			local d = ((q.cf.Position - at) * V(1, 0, 1)).Magnitude
			if q ~= m and not q.dead and d < R then table.insert(list, { d, q.view.model, q.side, 0.88 }) end
		end
		for _, ch in CS:GetTagged("Man") do
			local r, h = ch:FindFirstChild("HumanoidRootPart"), ch:FindFirstChildOfClass("Humanoid")
			local p = Players:GetPlayerFromCharacter(ch)
			if not r or not h or h.Health <= 0 or p == me or p and aboard[p.UserId] or not ch:IsDescendantOf(workspace) then continue end
			local d = ((r.Position - at) * V(1, 0, 1)).Magnitude
			if d < R then table.insert(list, { d, ch, ch:GetAttribute("Side") or p and p:GetAttribute("Side"), 0.55 }) end
		end
		table.sort(list, function(a, b) return a[1] < b[1] end)
		for i = 1, MANY do
			local q, h = list[i], pool[i]
			if q and not h then h = Instance.new("Highlight") h.DepthMode = Enum.HighlightDepthMode.Occluded h.OutlineTransparency = 0 h.Parent = marks pool[i] = h end
			if h then h.Enabled = q ~= nil if q then local c = q[3] == m.side and ALLY or FOE h.Adornee, h.FillTransparency, h.FillColor, h.OutlineColor = q[2], q[4], c, c end end
		end
	end
	local label = Ui.box(all, 0, 0, 260, 62, { AnchorPoint = V2(0.5, 0) }) Ui.fit(label)
	local meters = Ui.text(label, "", 0, 0, 260, 32, { max = 28, heavy = true, low = true })
	local time = Ui.text(label, "", 0, 32, 260, 26, { max = 20, low = true, color = C.amber })
	Run:BindToRenderStep("artyHud", Enum.RenderPriority.Camera.Value + 5, function()
		local m = D.mac
		local show = m ~= nil and not m.dead and D.sight and m.c.lob ~= nil and D.hold == "main" and Aim.at ~= nil
		all.Visible = show
		if not show then
			if home.Parent then home.Parent = nil Land.look = nil for _, h in pool do h.Enabled = false end end
			return
		end
		home.Parent = cam
		local w = m.c.guns[1]
		local sh = w.shells[D.shell or 1] or w.shells[1]
		local L = D.far or 100
		local at = Aim.at
		local view = cam.ViewportSize
		local dist = (cam.CFrame.Position - at).Magnitude
		Land.look = dist < 640 and at + V(0, 14, 0) or nil
		if os.clock() > markT then markT = os.clock() + 0.2 mark(m, at, dist * 1.1) end
		local px = 2 / dist / math.tan(math.rad(cam.FieldOfView / 2)) * view.Y / 2 -- пикселей в двух стадах
		local R = math.max(Aim.cep(sh, L), 24 / px)
		Aim.px = R * px
		local bad = Aim.banned(m, at)
		local still = (D.off or 0) < 0.03
		local color = bad and DIM.red or still and DIM.bone or DIM.amber -- линия светится сама, полный цвет слепит
		local th = math.max(dist * 0.0032, 0.3)
		local a0 = on(at, 0, R)
		for i = 1, N do
			local b0 = on(at, i / N * 2 * math.pi, R)
			lay(line[i], a0, b0, th, 0.5 + th * 0.4, th * 0.3) lay(under[i], a0, b0, th * 2.4, 0.42 + th * 0.4)
			line[i].Color = color
			a0 = b0
		end
		for i, t in teeth do local a = i * math.pi / 2 lay(t, on(at, a, R * 0.84), on(at, a, R), th, 0.52 + th * 0.4) t.Color = color end
		local n = w.salvo or 0
		for i = 1, n do
			local p = pips[i]
			if not p then p = bar(true) pips[i] = p end
			local a = (i - 0.5) / n * 2 * math.pi
			lay(p, on(at, a, R + th * 4), on(at, a, R + th * 9), th * 2.2, 0.5 + th * 0.4)
			local full = i <= (D.rack or n)
			p.Color = full and DIM.amber or C.dim p.Transparency = full and 0 or 0.6
		end
		for i = n + 1, #pips do pips[i].Transparency = 1 end
		-- подпись под нижним краем круга
		local f = (cam.CFrame.LookVector * V(1, 0, 1)).Unit
		local edge = cam:WorldToViewportPoint(at - f * (R + (n > 0 and th * 10 or 0)))
		label.Position = U(view.X / 2, edge.Y + 10 < view.Y - 216 and edge.Y + 10 or view.Y / 2 + 22) -- круг больше экрана: подпись у точки
		meters.Text = bad and Ui.up("Близко к базе") or math.floor(L / Cat.M + 0.5) .. " м"
		meters.TextColor3 = bad and C.red or C.bone
		local _, T = Cat.arc(sh, -L)
		time.Text = "летит " .. math.floor(T + 0.5) .. " с"
	end)
end
return Hud
