-- Экран бойца: здоровье и раны по частям тела, бинты, ячейки с оружием, патроны.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Guns = require(RS.Shared.Guns)
local Ui = require(script.Parent.Ui)
local Gun = require(script.Parent.Gun)
local Bar = { order = 62 }
local C, U = Ui.C, UDim2.fromOffset
local C3 = Color3.fromRGB
local LIMBS = { "body", "head", "larm", "rarm", "lleg", "rleg" }

function Bar.start()
	local gui = Ui.gui("Боец", 6)
	-- слева: человек и здоровье
	local left = Ui.touch and Ui.dock(gui, 0, 0, 14, 62, 232, 192) or Ui.dock(gui, 0, 1, 14, -14, 232, 192)
	Ui.plate(left, "status", 0, 0, 232, 192)
	local man = {}
	for _, l in LIMBS do man[l] = Ui.img(left, "b_" .. l, 20, 21, 97, 150, { ZIndex = 2 }) end
	local hpT = Ui.text(left, "100", 116, 24, 92, 46, { max = 44, heavy = true, z = 2 })
	local _, setHp = Ui.bar(left, 118, 74, 90, 15, { ZIndex = 2 })
	local band = Ui.img(left, "g_bandage", 118, 98, 44, 32, { ZIndex = 2 })
	local bandT = Ui.text(left, "", 164, 100, 44, 28, { max = 23, left = true, z = 2, low = true })
	Ui.img(left, "g_medkit", 118, 134, 44, 32, { ZIndex = 2 })
	local medT = Ui.text(left, "", 164, 136, 44, 28, { max = 23, left = true, z = 2, low = true })
	-- ячейки
	local mid = Ui.dock(gui, 0.5, 1, 0, -14, 660, 58)
	local slot, lastIn = {}, {}
	for n = 1, 6 do
		local w = 106
		local b = Ui.plate(mid, "slotw", (n - 1) * (w + 4.8), 2, w, 55, { button = true })
		local ic = Ui.img(b, "g_ak12", 25, 9, 71, 37, { ZIndex = 2 })
		local ct = Ui.text(b, "", 66, 28, 30, 18, { max = 15, right = true, z = 3, low = true })
		Ui.live(b, "g_" .. n, 7, 7, 17, { ZIndex = 3 })
		b.Activated:Connect(function() if not Gun.away() then Gun.slot(n) end end)
		slot[n] = { b = b, ic = ic, ct = ct }
		lastIn[n] = Gun.Slot[n] and Gun.Slot[n][1]
	end
	-- справа: оружие и патроны
	local right = Ui.touch and Ui.dock(gui, 1, 0, -14, 96, 280, 116) or Ui.dock(gui, 1, 1, -14, -14, 280, 116)
	Ui.plate(right, "gun", 0, 0, 280, 116)
	local pic = Ui.img(right, "g_ak12", 24, 25, 122, 50, { ZIndex = 2 })
	local name = Ui.text(right, "", 24, 74, 122, 20, { max = 16, z = 2, color = C.dim })
	local am = Ui.text(right, "", 146, 24, 66, 52, { max = 46, heavy = true, right = true, z = 2 })
	local sp = Ui.text(right, "", 217, 40, 42, 30, { max = 24, left = true, z = 2, color = C.dim, low = true })
	local st = Ui.text(right, "", 146, 74, 112, 20, { max = 16, z = 2, color = C.amber })
	-- надпись над ячейками: ран нет, рука оторвана
	local note = Ui.text(gui, "", 0, 0, 420, 26, { max = 21, color = C.amber }) note.AnchorPoint = Vector2.new(0.5, 1) note.Position = UDim2.new(0.5, 0, 1, -100) Ui.fit(note)
	local noteAt = -9

	local hpWas = 100
	local function men()
		local c = me.Character
		local h = c and c:FindFirstChildOfClass("Humanoid")
		local hp = h and math.ceil(h.Health) or 0
		hpT.Text = tostring(hp)
		hpT.TextColor3 = hp <= 30 and C.red or C.bone
		setHp(hp / 100, hp <= 30 and C.red or hp <= 60 and C.amber or C.green)
		if hp < hpWas - 4 then Ui.pop(hpT, 0.75) end
		hpWas = hp
		for _, l in LIMBS do
			local w = c and c:GetAttribute("w_" .. l) or 0
			man[l].ImageColor3 = w == 1 and (os.clock() % 0.9 < 0.5 and C.red or C3(150, 48, 36)) or w == 2 and C.amber or C.white
			man[l].ImageTransparency = w >= 3 and 0.8 or 0
		end
	end
	local function refresh()
		local q = Guns.By[Gun.id]
		if q then lastIn[q.slot] = q.id end
		for n, s in slot do
			local g = Guns.By[lastIn[n] or ""]
			if not g then continue end
			Ui.set(s.ic, "g_" .. g.id)
			local left0 = g.count and (Gun.count[g.id] or 0) or nil
			s.ct.Text = left0 and tostring(left0) or ""
			s.ic.ImageTransparency = left0 == 0 and 0.6 or 0
			Ui.set(s.b, q and q.slot == n and "slotwOn" or "slotw")
		end
		bandT.Text, medT.Text = tostring(Gun.count.bandage or 0), tostring(Gun.count.medkit or 0)
		right.Visible = q ~= nil and not Gun.away()
		if q then
			Ui.set(pic, "g_" .. q.id)
			name.Text = Ui.up(q.name)
			local n = q.mag and Gun.ammo[q.id] or Gun.count[q.id]
			am.Text = n and tostring(n) or ""
			am.TextColor3 = n and n <= (q.mag or 0) * 0.2 and C.red or C.bone
			sp.Text = q.mag and tostring(Gun.spare[q.id] or 0) or ""
			local cur = Gun.state and Gun.state()
			st.Text = cur and cur.kind == "reload" and Ui.up("Зарядка") or ""
		end
		if Gun.note then note.Text = Ui.up(Gun.note) Gun.note = nil noteAt = os.clock() Ui.pop(note, 0.8) end
	end
	Gun.Changed:Connect(refresh)
	refresh()
	local acc = 0
	Run.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.08 then return end
		acc = 0
		local on = not Gun.away() and not Bar.hidden -- в технике, зале и ангаре панели бойца нет
		if gui.Enabled ~= on then gui.Enabled = on if on then refresh() end end
		note.Visible = os.clock() - noteAt < 1.6
		if on then men() end
	end)
end
return Bar
