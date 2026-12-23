-- Цели боя на экране и на карте: точки A, B, C, флаг в середине, базы. Считает сервер (Services/LobbyMode), здесь только показ.
-- Щит цели: стальной, пока ничья, и заливается снизу цветом стороны, что её берёт. У базы щит пустеет вместе с хп.
-- Под счётом щиты в ряд, над самой точкой щит с метрами, на радаре маленький щит у края. На земле круг и мачта: флаг поднимается, пока точку берут.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Cat = require(RS.Shared.Catalog)
local Ground = require(RS.Shared.Ground)
local Map = require(RS.Shared.Map) :: any
local Ui = require(script.Parent.Ui)
local Flags = require(script.Parent.Flags)
local Snd = require(script.Parent.GunSound)
local Radar = require(script.Parent.MachineRadar)
local Points = { order = 73, List = {} :: { any } } -- List: { id, at, c (-1 Синие, 1 Красные), own, hot }
local V, V2, CF, U, C3 = Vector3.new, Vector2.new, CFrame.new, UDim2.fromOffset, Color3.fromRGB
local cam = workspace.CurrentCamera
local ART = { red = "k_pt_r", blue = "k_pt_b" }

-- щит размером s: badge.set(цель)
function Points.badge(parent: Instance, s: number, id: string)
	local f = Ui.box(parent, 0, 0, s, s)
	f.AnchorPoint = V2(0.5, 0.5)
	Ui.img(f, "k_pt_n", 0, 0, s, s)
	local win = Ui.new("Frame", f, { AnchorPoint = V2(0, 1), Position = U(0, s), Size = U(s, 0), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 2 })
	local full = Ui.img(win, "k_pt_r", 0, 0, s, s, { AnchorPoint = V2(0, 1), Position = UDim2.fromScale(0, 1) })
	if id == "center" then Ui.img(f, "k_pt_f", s * 0.24, s * 0.2, s * 0.56, s * 0.56, { ZIndex = 3 })
	elseif #id == 1 then Ui.text(f, id, 0, s * 0.18, s, s * 0.54, { max = math.floor(s * 0.52), heavy = true, z = 3, low = true, line = math.max(s / 34, 1) }) end
	local side
	return {
		f = f,
		set = function(q)
			local want = q.c > 0 and "red" or "blue"
			if want ~= side then side = want Ui.set(full, ART[want]) end
			-- щит занимает в картинке не всю высоту: заливка идёт от его низа до верха
			local k = math.abs(q.c)
			win.Size = U(s, k <= 0 and 0 or s * (0.06 + 0.9 * k))
			win.Visible = k > 0.01
		end,
	}
end
-- выход true: цели нужны (игрок в бою)
local function live(): boolean
	local ch = me.Character
	return ch ~= nil and me:GetAttribute("Side") ~= nil and not ch:GetAttribute("Hall") and not ch:GetAttribute("Hangar")
end

function Points.start()
	local gui = Ui.gui("Цели", 5)
	local strip = Ui.hang(gui, 0.5, 0, 0, 98, 240, 58)
	local row: { any } = {}
	local marks: { [string]: any } = {}
	local worlds: { [string]: any } = {}

	-- ---------- на карте ----------
	local TINT = { red = C3(196, 40, 30), blue = C3(36, 92, 196), none = C3(222, 216, 196) }
	local function build(q)
		local f = Instance.new("Folder") f.Name = "Цель " .. q.id
		local w = { f = f, ring = {}, at = q.at }
		local n = 72
		local r = q.r
		for i = 0, n - 1 do
			local a = i / n * math.pi * 2
			local x, z = q.at.X + math.cos(a) * r, q.at.Z + math.sin(a) * r
			if i % 3 == 2 then continue end -- пунктир
			local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			local y = Ground.height(x, z)
			local up = Ground.normal(x, z)
			local along = V(-math.sin(a), 0, math.cos(a))
			p.Size, p.Material, p.Color = V(1.5, 0.5, r * 2 * math.pi / n), Enum.Material.SmoothPlastic, TINT.none
			p.CFrame = CFrame.lookAt(V(x, y + 0.25, z), V(x, y + 0.25, z) + (along - up * along:Dot(up)).Unit, up)
			p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			p.Parent = f table.insert(w.ring, p)
		end
		-- мачта такая же, как на базах
		local base = q.pole or CF(q.at)
		local src = workspace:FindFirstChild("База") and workspace["База"]:FindFirstChild("pole", true)
		if src and src:IsA("BasePart") then
			local plan = (require(RS.Shared.BasePlan) :: any).art.pole
			local p = src:Clone() p.CFrame = base * CF(plan[3], plan[4], plan[5]) p.Parent = f
		end
		w.base = base
		w.flags = {}
		f.Parent = workspace
		return w
	end
	local function raise(w, q, t: number)
		local side = q.c > 0.01 and "red" or q.c < -0.01 and "blue" or nil
		for _, s in { "red", "blue" } do
			local g = w.flags[s]
			if s ~= side then if g and g.f.Parent then g.f.Parent = nil end continue end
			if not g then local step, f = Flags.new(w.f, w.base, s) g = { step = step, f = f } w.flags[s] = g end
			if not g.f.Parent then g.f.Parent = w.f end
			if (cam.CFrame.Position - q.at).Magnitude < 900 then g.step(t, w.base * CF(0, -(1 - math.abs(q.c)) * 25, 0)) end
		end
		local col = q.own and TINT[q.own] or TINT.none
		if w.col ~= col then w.col = col for _, p in w.ring do p.Color = col end end
	end

	-- ---------- список целей ----------
	local was: { [string]: string } = {}
	local function read()
		local l = {}
		local id = workspace:GetAttribute("ModeId")
		if id == "base" then
			local full = workspace:GetAttribute("Full") or 1
			for s, k in { red = "Red", blue = "Blue" } do
				local b = Map.Bases and Map.Bases[s]
				if b then table.insert(l, { id = s, base = true, at = b.at + V(0, 60, 0), c = (s == "red" and 1 or -1) * math.clamp((workspace:GetAttribute(k) or 0) / full, 0, 1), own = s }) end
			end
		elseif id then
			local f = workspace:FindFirstChild("Точки")
			for _, p in f and f:GetChildren() or {} do
				table.insert(l, { id = p:GetAttribute("Id"), at = p.Position, r = p:GetAttribute("R"), pole = p:GetAttribute("Pole"), c = p:GetAttribute("C") or 0, own = p:GetAttribute("Own"), hot = p:GetAttribute("Foe") })
			end
			table.sort(l, function(a, b) return a.id < b.id end)
		end
		Points.List = l
	end
	local key = ""
	local function rebuild()
		for _, b in row do b.f:Destroy() end row = {}
		for k, w in worlds do w.f:Destroy() worlds[k] = nil end
		for k, m in marks do m.f:Destroy() marks[k] = nil end
		table.clear(was)
		local n = 0 for _, q in Points.List do if not q.base then n += 1 end end
		Ui.lower(n > 0 and 60 or 0)
		local i = 0
		for _, q in Points.List do
			if q.base then continue end
			i += 1
			local b = Points.badge(strip, 56, q.id)
			b.f.Position = U(120 + (i - (n + 1) / 2) * 62, 29)
			row[i] = b b.id = q.id
			worlds[q.id] = build(q)
		end
	end
	local acc = 1
	Run:BindToRenderStep("points", Enum.RenderPriority.Camera.Value + 6, function(dt)
		acc += dt
		if acc > 0.1 then
			acc = 0
			read()
			local k = "" for _, q in Points.List do k ..= q.id end
			if k ~= key then key = k rebuild() end
		end
		local on = live()
		local phase = workspace:GetAttribute("Phase")
		strip.Visible = on and (phase == "fight" or phase == "count")
		local side = me:GetAttribute("Side")
		local t = os.clock()
		local i = 0
		local view, from = cam.ViewportSize, cam.CFrame.Position
		local z = view.Y / 760
		for _, q in Points.List do
			if not q.base then
				i += 1
				local b = row[i]
				if not b then continue end
				b.set(q)
				local s = q.hot and 1 + 0.07 * math.sin(t * 9) or 1 -- обе стороны в круге: щит бьётся
				b.f.Size = U(56, 56)
				if b.scale ~= s then b.scale = s b.fit = b.fit or Ui.new("UIScale", b.f, {}) b.fit.Scale = s end
				-- точка перешла к другой стороне
				local now = q.own or "none"
				if was[q.id] and was[q.id] ~= now and on then
					Ui.pop(b.f, 1.4)
					if q.own then Snd.here("click", 170, q.own == side and 1.1 or 0.55) end
				end
				was[q.id] = now
				local w = worlds[q.id]
				if w then raise(w, q, t) end
			end
			-- щит над целью
			local m = marks[q.id]
			if not m then
				local f = Ui.new("Frame", gui, { AnchorPoint = V2(0.5, 1), Size = U(120, 62), BackgroundTransparency = 1 })
				Ui.fit(f)
				local b = Points.badge(f, 40, q.id) b.f.Position = U(60, 20)
				m = { f = f, b = b, far = Ui.text(f, "", 0, 40, 120, 20, { max = 16, low = true, heavy = true }) }
				marks[q.id] = m
			end
			local s, see = cam:WorldToViewportPoint(q.at + V(0, q.base and 40 or 52, 0))
			local mine = q.base and q.own == side -- своя база на экране не нужна, она на радаре
			local show = on and see and not mine and phase == "fight" and s.Y > 190 * z and s.Y < view.Y - 200 * z and not Radar.under(s.X, s.Y, view)
			m.f.Visible = show
			if show then
				m.b.set(q)
				m.f.Position = U(s.X, s.Y)
				local d = (q.at - from).Magnitude / Cat.M
				m.far.Text = d < 1000 and math.floor(d + 0.5) .. " м" or string.format("%.1f км", d / 1000):gsub("%.", ",")
				-- у самого прицела щит почти прозрачный, чтобы не мешать целиться
				local near = (V2(s.X, s.Y - 20 * z) - view / 2).Magnitude / z
				local a = math.clamp((near - 50) / 70, 0.25, 1)
				if m.a ~= a then
					m.a = a
					for _, x in m.f:GetDescendants() do if x:IsA("ImageLabel") then x.ImageTransparency = 1 - a elseif x:IsA("TextLabel") then x.TextTransparency = 1 - a elseif x:IsA("UIStroke") then x.Transparency = 1 - a end end
				end
			end
		end
	end)
end
return Points
