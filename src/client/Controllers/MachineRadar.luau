-- Разведка на экране. Метки вражеской авиации, которую нашёл наш разведчик: видит вся сторона, и пехота тоже.
-- У самого разведчика ещё круглый экран: он в середине, верх экрана это его нос, враг красная точка.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Ui = require(script.Parent.Ui)
local MW = require(script.Parent.MachineWorld)
local Fly = require(script.Parent.MachineFly)
local Cat = require(RS.Shared.Catalog)
local Radar = { order = 73, HOLD = 1.3, Seen = {} :: { [number]: number } }
local C = Ui.C
local V2, U = Vector2.new, UDim2.fromOffset
local cam = workspace.CurrentCamera
local me = game:GetService("Players").LocalPlayer
local SIZE, FACE = 216, 216 * 0.5 * 0.716 -- рамка и стекло внутри неё

function Radar.start()
	local gui = Ui.gui("Разведка", 6)
	RS:WaitForChild("MachineSpot").OnClientEvent:Connect(function(l) local t = os.clock() for _, id in l do Radar.Seen[id] = t end end)
	local function bar(p, x, y, w, h, a, color, z) return Ui.new("Frame", p, { AnchorPoint = V2(0.5, 0.5), Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), Rotation = a, BackgroundColor3 = color, BorderSizePixel = 0, ZIndex = z or 1 }) end
	-- метка в мире: уголок над целью, имя и метры; за краем экрана стрелка у края
	local marks = {}
	local function mark()
		local f = Ui.new("Frame", gui, { AnchorPoint = V2(0.5, 0.5), Size = U(150, 60), BackgroundTransparency = 1 })
		Ui.fit(f)
		local arrow = Ui.new("Frame", f, { AnchorPoint = V2(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 44), Size = U(26, 26), BackgroundTransparency = 1 })
		for _, s in { -1, 1 } do bar(arrow, s * 4.6, 0, 15, 5, s * -45, C.ink) end
		for _, s in { -1, 1 } do bar(arrow, s * 4.6, 0, 13, 3, s * -45, C.red, 2) end
		return { f = f, arrow = arrow, name = Ui.text(f, "", 0, 0, 150, 18, { max = 15 }), far = Ui.text(f, "", 0, 17, 150, 18, { max = 15, low = true, color = C.red }) }
	end
	-- экран разведчика
	local dock = Ui.dock(gui, 1, 1, -48, -198, SIZE, SIZE)
	Ui.plate(dock, "scope", 0, 0, SIZE, SIZE)
	local face = Ui.new("Frame", dock, { AnchorPoint = V2(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(FACE * 2, FACE * 2), BackgroundTransparency = 1, ZIndex = 2 })
	local beam = {}
	for i = 0, 11 do -- луч с угасающим следом
		local h = Ui.new("Frame", face, { AnchorPoint = V2(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = U(2.4, FACE * 1.97), BackgroundTransparency = 1, ZIndex = 2 })
		Ui.new("Frame", h, { Size = UDim2.fromScale(1, 0.5), BackgroundColor3 = Color3.fromRGB(120, 214, 128), BackgroundTransparency = 0.25 + i * 0.062, BorderSizePixel = 0, ZIndex = 2 })
		beam[i + 1] = h
	end
	bar(face, 0, 0, 5, 5, 0, C.bone, 4) bar(face, 0, -8, 2, 12, 0, C.bone, 4)
	local blips = {}
	local function blip()
		local f = Ui.new("Frame", face, { AnchorPoint = V2(0.5, 0.5), Size = U(30, 30), BackgroundTransparency = 1, ZIndex = 5 })
		local halo = bar(f, 0, 0, 17, 17, 0, C.red, 5) Ui.new("UICorner", halo, { CornerRadius = UDim.new(1, 0) })
		local d = bar(f, 0, 0, 9, 9, 0, Color3.fromRGB(255, 58, 44), 6) Ui.new("UICorner", d, { CornerRadius = UDim.new(1, 0) })
		return { f = f, d = d, halo = halo }
	end
	local a = 0
	Run:BindToRenderStep("radar", Enum.RenderPriority.Camera.Value + 6, function(dt)
		local ch = me.Character
		local side = me:GetAttribute("Side")
		local on = ch ~= nil and side ~= nil and not ch:GetAttribute("Hangar") and not ch:GetAttribute("Hall")
		local m = Fly.mac
		if m and m.dead then m = nil end
		local t = os.clock()
		local from = cam.CFrame.Position
		local view = cam.ViewportSize
		local used = {}
		local scout = on and m ~= nil and m.c.radar ~= nil
		dock.Visible = scout
		if scout then
			a = (a + dt * 150) % 360
			for i, h in beam do h.Rotation = a - (i - 1) * 1.7 end
		end
		if on then
			for id, at in Radar.Seen do
				local q = MW.All[id]
				if not q or q.dead or q.side == side or t - at > Radar.HOLD then Radar.Seen[id] = nil continue end
				used[id] = true
				local w = marks[id]
				if not w then w = mark() marks[id] = w w.name.Text = q.c.name w.f.Name = q.kind end
				local p = q.cf.Position + Vector3.new(0, (q.c.mid or 4) + 7, 0)
				local s, see = cam:WorldToViewportPoint(p)
				local x, y = s.X, s.Y - 24
				local far = false
				if not see then -- за краем: к ближнему краю, стрелка в его сторону
					far = true
					local o = cam.CFrame:PointToObjectSpace(p)
					local d = V2(o.X, -o.Y)
					d = d.Magnitude > 0.01 and d.Unit or V2(0, 1)
					local k = math.min((view.X / 2 - 90) / math.max(math.abs(d.X), 1e-3), (view.Y / 2 - 200) / math.max(math.abs(d.Y), 1e-3))
					x, y = view.X / 2 + d.X * k, view.Y / 2 + d.Y * k
					w.arrow.Rotation = math.deg(math.atan2(d.Y, d.X)) - 90
				else w.arrow.Rotation = 0 end
				w.f.Visible = not far or m ~= nil -- пехоте стрелки по краям не нужны
				w.f.Position = U(x, y)
				w.far.Text = math.floor((q.cf.Position - from).Magnitude / Cat.M + 0.5) .. " м"
				if scout then
					local b = blips[id]
					if not b then b = blip() blips[id] = b end
					local _, yaw = m.cf:ToOrientation()
					local r = CFrame.Angles(0, -yaw, 0)
					local o = r * (q.cf.Position - m.cf.Position)
					local z = V2(o.X, o.Z) / (m.c.radar * Cat.M) * FACE
					if z.Magnitude > FACE - 6 then z = z.Unit * (FACE - 6) end
					b.f.Position = UDim2.new(0.5, z.X, 0.5, z.Y)
					-- точка вспыхивает, когда по ней прошёл луч, и медленно тускнеет
					local old = (a - math.deg(math.atan2(z.X, -z.Y))) % 360 / 360
					b.d.BackgroundTransparency = old * 0.45
					b.halo.BackgroundTransparency = 0.5 + old * 0.5
				end
			end
		end
		for id, w in marks do if not used[id] then w.f:Destroy() marks[id] = nil end end
		for id, b in blips do if not used[id] or not scout then b.f:Destroy() blips[id] = nil end end
	end)
end
return Radar
