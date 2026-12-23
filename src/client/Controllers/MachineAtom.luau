-- Самолёт с ядерной бомбой: вся вражеская сторона видит красный знак над ним с любого расстояния, на радаре он тоже красный знак.
-- Взлетел: короткая сирена. Сбросил бомбу или сбит: знак пропадает. Что везёт бомбу, решает сервер (Services/MachineNuke, событие atom).
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Cat = require(RS.Shared.Catalog)
local Ui = require(script.Parent.Ui)
local MW = require(script.Parent.MachineWorld)
local Snd = require(script.Parent.GunSound)
local Atom = { order = 75 }
local V2, U = Vector2.new, UDim2.fromOffset
local cam = workspace.CurrentCamera

-- враг ли это для меня и пора ли показывать
local function foe(m): boolean
	local ch = me.Character
	local side = me:GetAttribute("Side")
	return m.atom and not m.dead and side ~= nil and m.side ~= side and ch ~= nil and not ch:GetAttribute("Hangar") and not ch:GetAttribute("Hall")
end
Atom.foe = foe
function Atom.start()
	local gui = Ui.gui("Ядерная угроза", 7)
	local marks = {}
	local function mark()
		local f = Ui.new("Frame", gui, { AnchorPoint = V2(0.5, 0.5), Size = U(150, 112), BackgroundTransparency = 1 })
		Ui.fit(f)
		local s = Ui.img(f, "k_atom", 49, 0, 52, 52, { ZIndex = 2 })
		local arrow = Ui.new("Frame", f, { AnchorPoint = V2(0.5, 0.5), Position = U(75, 26), Size = U(84, 84), BackgroundTransparency = 1 })
		for _, k in { -1, 1 } do Ui.new("Frame", arrow, { AnchorPoint = V2(0.5, 0.5), Position = U(42 + k * 5, 79), Size = U(17, 5), Rotation = k * -45, BackgroundColor3 = Ui.C.red, BorderSizePixel = 0 }) end
		return { f = f, s = s, arrow = arrow, name = Ui.text(f, "", 0, 55, 150, 20, { max = 16 }), far = Ui.text(f, "", 0, 75, 150, 22, { max = 19, heavy = true, low = true, color = Ui.C.red }) }
	end
	MW.onAtom = function(m, on)
		if on and foe(m) then local s = Snd.loop(nil, "siren", 230, 0.8) if s then game:GetService("Debris"):AddItem(s, 4) end end
	end
	Run:BindToRenderStep("atom", Enum.RenderPriority.Camera.Value + 7, function()
		local view, from = cam.ViewportSize, cam.CFrame.Position
		local k = view.Y / 760
		for id, m in MW.All do
			local w = marks[id]
			if not foe(m) then if w then w.f:Destroy() marks[id] = nil end continue end
			if not w then w = mark() marks[id] = w w.name.Text = m.c.name Ui.pop(w.f, 1.5) end
			local p = m.cf.Position + Vector3.new(0, (m.c.mid or 4) + 10, 0)
			local s, see = cam:WorldToViewportPoint(p)
			local x, y = s.X, s.Y - 74 * k
			local x0, x1, y0, y1 = 96 * k, view.X - 270 * k, 150 * k, view.Y - 260 * k -- не лезть на радар, ленту и плашки
			if not see or x < x0 or x > x1 or y < y0 or y > y1 then -- за краем экрана: у края, стрелка в его сторону
				local o = cam.CFrame:PointToObjectSpace(p)
				local d = V2(o.X, -o.Y)
				d = d.Magnitude > 0.01 and d.Unit or V2(0, 1)
				local mx, my = (x0 + x1) / 2, (y0 + y1) / 2
				local q = math.min((x1 - x0) / 2 / math.max(math.abs(d.X), 1e-3), (y1 - y0) / 2 / math.max(math.abs(d.Y), 1e-3))
				x, y = mx + d.X * q, my + d.Y * q
				w.arrow.Rotation = math.deg(math.atan2(d.Y, d.X)) - 90
				w.arrow.Visible = true
			else w.arrow.Visible = false end
			w.f.Position = U(x, y)
			w.s.ImageTransparency = 0.25 * (0.5 + 0.5 * math.sin(os.clock() * 6)) -- дышит
			local d = (m.cf.Position - from).Magnitude / Cat.M
			w.far.Text = d < 1000 and math.floor(d + 0.5) .. " м" or string.format("%.1f км", d / 1000):gsub("%.", ",")
		end
		for id, w in marks do if not MW.All[id] then w.f:Destroy() marks[id] = nil end end
	end)
end
return Atom
