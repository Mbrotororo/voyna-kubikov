-- Разведка на экране. Метки вражеской авиации, которую нашёл наш разведчик. Лётчики и ПВО видят их на любом расстоянии,
-- остальные не дальше своего радара (Catalog.eye), а боец с зенитной ракетой в руках на её дальность.
-- Круглый экран с точками врагов: MachineCompass.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Ui = require(script.Parent.Ui)
local MW = require(script.Parent.MachineWorld)
local Fly = require(script.Parent.MachineFly)
local Cat = require(RS.Shared.Catalog)
local Guns = require(RS.Shared.Guns)
local Atom = require(script.Parent.MachineAtom)
local Radar = { order = 73, HOLD = 1.3, Seen = {} :: { [number]: number } }
local C = Ui.C
local V2, U = Vector2.new, UDim2.fromOffset
local cam = workspace.CurrentCamera
local me = game:GetService("Players").LocalPlayer

-- точка экрана под плашками (схема, приборы, радар, выбранная подвеска)? Метке там не место
function Radar.under(x: number, y: number, view: Vector2): boolean
	local k = view.Y / 760
	local l, r, b = x / k, (view.X - x) / k, (view.Y - y) / k
	return l < 370 and b < 345 or r < 370 and b < 225 or r < 225 and b < 345 or r < 290 and y / k < 240 or math.abs(x - view.X / 2) / k < 140 and b < 145
end
-- до скольки метров мне показывают наводку разведчика
local function reach(): number
	local m = MW.own
	if m and not m.dead then return (m.c.air or m.c.class == "aa") and 1e6 or Cat.eye(m.c) end
	local g = me.Character and Guns.By[me.Character:GetAttribute("Gun") or ""] :: any
	return g and g.seek and g.seek.air and g.reach or Cat.eye(nil)
end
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
	Run:BindToRenderStep("radar", Enum.RenderPriority.Camera.Value + 6, function(dt)
		local ch = me.Character
		local side = me:GetAttribute("Side")
		local on = ch ~= nil and side ~= nil and not ch:GetAttribute("Hangar") and not ch:GetAttribute("Hall")
		local m = Fly.mac
		if m and m.dead then m = nil end
		local t = os.clock()
		local from = cam.CFrame.Position
		local view = cam.ViewportSize
		local used, near = {}, {}
		local far = reach() * Cat.M
		if on then
			for id, at in Radar.Seen do
				local q = MW.All[id]
				if not q or q.dead or q.side == side or t - at > Radar.HOLD then Radar.Seen[id] = nil continue end
				if q.atom and Atom.foe(q) then continue end -- над ним уже стоит ядерный знак
				if (q.cf.Position - from).Magnitude > far then continue end
				used[id] = true
				local w = marks[id]
				if not w then w = mark() marks[id] = w w.name.Text = q.c.name w.f.Name = q.kind end
				local p = q.cf.Position + Vector3.new(0, (q.c.mid or 4) + 7, 0)
				local s, see = cam:WorldToViewportPoint(p)
				local x, y = s.X, s.Y - 24
				local out = false
				if not see then -- за краем: к ближнему краю, стрелка в его сторону
					out = true
					local o = cam.CFrame:PointToObjectSpace(p)
					local d = V2(o.X, -o.Y)
					d = d.Magnitude > 0.01 and d.Unit or V2(0, 1)
					local k = math.min((view.X / 2 - 90) / math.max(math.abs(d.X), 1e-3), (view.Y / 2 - 200) / math.max(math.abs(d.Y), 1e-3))
					x, y = view.X / 2 + d.X * k, view.Y / 2 + d.Y * k
					w.arrow.Rotation = math.deg(math.atan2(d.Y, d.X)) - 90
				else w.arrow.Rotation = 0 end
				w.f.Visible = (not out or m ~= nil) and (out or not Radar.under(x, y, view)) -- пехоте стрелки по краям не нужны
				if w.f.Visible then table.insert(near, { w, x, y, (q.cf.Position - from).Magnitude }) end
				w.f.Position = U(x, y)
				w.far.Text = math.floor((q.cf.Position - from).Magnitude / Cat.M + 0.5) .. " м"
			end
		end
		-- враги рядом на экране: подпись только у ближнего, у дальних остаётся уголок
		table.sort(near, function(a, b) return a[4] < b[4] end)
		local z = view.Y / 760
		for i, a in near do
			local clear = true
			for j = 1, i - 1 do local b = near[j] if b[5] and math.abs(a[2] - b[2]) < 105 * z and math.abs(a[3] - b[3]) < 46 * z then clear = false break end end
			a[5] = clear
			a[1].name.Visible, a[1].far.Visible = clear, clear
		end
		for id, w in marks do if not used[id] then w.f:Destroy() marks[id] = nil end end
	end)
end
return Radar
